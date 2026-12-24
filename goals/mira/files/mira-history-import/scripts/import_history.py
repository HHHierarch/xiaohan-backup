#!/usr/bin/env python3
"""Import ChatGPT / Gemini official exports into a local, searchable history library.

No network access. Standard library only.
Outputs normalized JSONL + one Markdown file per conversation + an index/manifest
that makes re-imports incremental (unchanged conversations are skipped).
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
import zipfile
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Iterable

SCHEMA_VERSION = 1
SECRET_PATTERNS = [
    (re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"), "[REDACTED_API_KEY]"),
    (re.compile(r"\bAIza[0-9A-Za-z_-]{20,}\b"), "[REDACTED_API_KEY]"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b"), "[REDACTED_TOKEN]"),
    (re.compile(r"(?i)\b(password|passwd|密码)\s*[:=：]\s*\S+"), r"\1: [REDACTED]"),
]


@dataclass
class Message:
    role: str
    content: str
    created_at: str | None = None
    source_message_id: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class Conversation:
    source: str  # chatgpt | gemini
    conversation_id: str
    title: str
    created_at: str | None
    updated_at: str | None
    messages: list[Message]
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def content_hash(self) -> str:
        payload = json.dumps(
            {
                "source": self.source,
                "id": self.conversation_id,
                "title": self.title,
                "messages": [asdict(m) for m in self.messages],
            },
            ensure_ascii=False,
            sort_keys=True,
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def iso_from_epoch(value: Any) -> str | None:
    if value is None:
        return None
    try:
        return datetime.fromtimestamp(float(value), tz=timezone.utc).isoformat()
    except (TypeError, ValueError, OSError):
        return None


def parse_time(value: Any) -> datetime | None:
    if not value:
        return None
    if isinstance(value, (int, float)):
        try:
            return datetime.fromtimestamp(float(value), tz=timezone.utc)
        except (ValueError, OSError):
            return None
    text = str(value).strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(text)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def redact(text: str) -> str:
    for pattern, replacement in SECRET_PATTERNS:
        text = pattern.sub(replacement, text)
    return text


class HtmlToText(HTMLParser):
    BLOCK = {"p", "div", "section", "article", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.in_pre = False
        self.href: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = dict(attrs)
        if tag == "br":
            self.parts.append("\n")
        elif tag == "pre":
            self.in_pre = True
            self.parts.append("\n```\n")
        elif tag == "code" and not self.in_pre:
            self.parts.append("`")
        elif tag == "a":
            self.href = attr.get("href")
            self.parts.append("[")
        elif tag in self.BLOCK:
            self.parts.append("\n")
        elif tag == "li":
            self.parts.append("- ")

    def handle_endtag(self, tag: str) -> None:
        if tag == "pre":
            self.in_pre = False
            self.parts.append("\n```\n")
        elif tag == "code" and not self.in_pre:
            self.parts.append("`")
        elif tag == "a":
            self.parts.append(f"]({self.href})" if self.href else "]")
            self.href = None
        elif tag in self.BLOCK:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        self.parts.append(data)

    def text(self) -> str:
        raw = html.unescape("".join(self.parts))
        raw = re.sub(r"[ \t]+\n", "\n", raw)
        raw = re.sub(r"\n{3,}", "\n\n", raw)
        return raw.strip()


def html_to_text(value: str) -> str:
    parser = HtmlToText()
    try:
        parser.feed(value)
        parser.close()
        return parser.text()
    except Exception:
        return re.sub(r"<[^>]+>", " ", html.unescape(value)).strip()


# ---------------------------------------------------------------- ChatGPT
def chatgpt_content_text(content: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    meta: dict[str, Any] = {}
    ctype = content.get("content_type")
    if ctype == "user_editable_context":
        profile = content.get("user_profile") or ""
        instructions = content.get("user_instructions") or ""
        meta["user_profile"] = profile
        meta["user_instructions"] = instructions
        return "", meta
    parts = content.get("parts") or []
    texts: list[str] = []
    for part in parts:
        if isinstance(part, str):
            texts.append(part)
        elif isinstance(part, dict):
            if part.get("content_type") in {"image_asset_pointer", "audio_asset_pointer"}:
                texts.append(f"[{part.get('content_type')}: attachment omitted]")
            elif isinstance(part.get("text"), str):
                texts.append(part["text"])
    if not texts and isinstance(content.get("text"), str):
        texts.append(content["text"])
    return "\n".join(t for t in texts if t).strip(), meta


def parse_chatgpt(data: Any) -> list[Conversation]:
    if isinstance(data, dict):
        data = data.get("conversations") or [data]
    conversations: list[Conversation] = []
    for conv in data or []:
        if not isinstance(conv, dict) or "mapping" not in conv:
            continue
        mapping: dict[str, Any] = conv.get("mapping") or {}
        # Walk the kept branch: current_node -> parent -> ... -> root.
        ordered_nodes: list[dict[str, Any]] = []
        node_id = conv.get("current_node")
        seen: set[str] = set()
        while node_id and node_id in mapping and node_id not in seen:
            seen.add(node_id)
            node = mapping[node_id]
            ordered_nodes.append(node)
            node_id = node.get("parent")
        ordered_nodes.reverse()
        if not ordered_nodes:  # fallback: every node, sorted by message time
            ordered_nodes = sorted(
                mapping.values(),
                key=lambda n: ((n.get("message") or {}).get("create_time") or 0),
            )
        messages: list[Message] = []
        hints: dict[str, Any] = {}
        for node in ordered_nodes:
            msg = node.get("message") or {}
            role = ((msg.get("author") or {}).get("role") or "").strip()
            if role not in {"user", "assistant", "system", "tool"}:
                continue
            text, meta = chatgpt_content_text(msg.get("content") or {})
            if meta.get("user_profile") or meta.get("user_instructions"):
                hints.update({k: v for k, v in meta.items() if v})
                continue
            if role == "system" or not text:
                continue
            messages.append(
                Message(
                    role=role,
                    content=text,
                    created_at=iso_from_epoch(msg.get("create_time")),
                    source_message_id=msg.get("id") or node.get("id"),
                    metadata={"model": (msg.get("metadata") or {}).get("model_slug")},
                )
            )
        if not messages:
            continue
        conversations.append(
            Conversation(
                source="chatgpt",
                conversation_id=str(conv.get("id") or conv.get("conversation_id") or hashlib.sha1(json.dumps(conv, sort_keys=True, default=str).encode()).hexdigest()[:16]),
                title=str(conv.get("title") or "Untitled"),
                created_at=iso_from_epoch(conv.get("create_time")),
                updated_at=iso_from_epoch(conv.get("update_time")),
                messages=messages,
                metadata={"profile_hints": hints} if hints else {},
            )
        )
    return conversations


# ----------------------------------------------------------------- Gemini
def gemini_prompt(item: dict[str, Any]) -> str:
    title = str(item.get("title") or "")
    for prefix in ("Prompted ", "Asked ", "You asked ", "你问了", "提示："):
        if title.startswith(prefix):
            return title[len(prefix):].strip()
    return title.strip()


def gemini_response(item: dict[str, Any]) -> str:
    chunks: list[str] = []
    for entry in item.get("safeHtmlItem") or []:
        if isinstance(entry, dict) and entry.get("html"):
            chunks.append(html_to_text(str(entry["html"])))
    if not chunks:
        for sub in item.get("subtitles") or []:
            if isinstance(sub, dict) and sub.get("name"):
                chunks.append(html_to_text(str(sub["name"])))
    if not chunks and item.get("description"):
        chunks.append(html_to_text(str(item["description"])))
    return "\n\n".join(c for c in chunks if c).strip()


def parse_gemini(data: Any, gap_minutes: int = 30) -> list[Conversation]:
    items = data if isinstance(data, list) else (data.get("items") or [])
    turns: list[dict[str, Any]] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        header = str(item.get("header") or "")
        products = item.get("products") or []
        if header and "Gemini" not in header and not any("Gemini" in str(p) for p in products):
            continue
        prompt = gemini_prompt(item)
        if not prompt:
            continue
        turns.append(
            {
                "prompt": prompt,
                "response": gemini_response(item),
                "time": parse_time(item.get("time")),
                "time_raw": item.get("time"),
                "url": item.get("titleUrl") or item.get("url"),
            }
        )
    turns.sort(key=lambda t: t["time"] or datetime.min.replace(tzinfo=timezone.utc))

    groups: list[list[dict[str, Any]]] = []
    for turn in turns:
        placed = False
        if turn["url"]:
            for group in groups:
                if group and group[0]["url"] == turn["url"]:
                    group.append(turn)
                    placed = True
                    break
        if placed:
            continue
        if groups and not turn["url"]:
            last = groups[-1][-1]
            if (
                last["time"] and turn["time"]
                and abs((turn["time"] - last["time"]).total_seconds()) <= gap_minutes * 60
                and not last["url"]
            ):
                groups[-1].append(turn)
                continue
        groups.append([turn])

    conversations: list[Conversation] = []
    for group in groups:
        first = group[0]
        stamp = first["time"].strftime("%Y%m%d%H%M%S") if first["time"] else "unknown"
        seed = first["url"] or f"{stamp}:{first['prompt'][:120]}"
        cid = "gemini-" + hashlib.sha1(seed.encode("utf-8")).hexdigest()[:16]
        messages: list[Message] = []
        for turn in group:
            when = turn["time"].isoformat() if turn["time"] else None
            messages.append(Message(role="user", content=turn["prompt"], created_at=when))
            if turn["response"]:
                messages.append(Message(role="assistant", content=turn["response"], created_at=when))
        conversations.append(
            Conversation(
                source="gemini",
                conversation_id=cid,
                title=first["prompt"][:80] or "Gemini conversation",
                created_at=group[0]["time"].isoformat() if group[0]["time"] else None,
                updated_at=group[-1]["time"].isoformat() if group[-1]["time"] else None,
                messages=messages,
                metadata={"reconstructed": True, "source_url": first["url"]},
            )
        )
    return conversations


# ------------------------------------------------------------------ input
def iter_json_payloads(path: Path) -> Iterable[tuple[str, Any]]:
    if path.is_dir():
        for child in sorted(path.rglob("*.json")):
            yield from iter_json_payloads(child)
        return
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as archive:
            for name in sorted(archive.namelist()):
                if not name.lower().endswith(".json"):
                    continue
                try:
                    yield name, json.loads(archive.read(name).decode("utf-8", errors="replace"))
                except (json.JSONDecodeError, UnicodeDecodeError):
                    continue
        return
    if path.suffix.lower() == ".json":
        yield path.name, json.loads(path.read_text(encoding="utf-8", errors="replace"))


def detect_and_parse(name: str, data: Any, source: str) -> list[Conversation]:
    lower = name.lower()
    if source == "chatgpt" or (source == "auto" and "conversation" in lower):
        return parse_chatgpt(data)
    if source == "gemini" or (source == "auto" and "myactivity" in lower.replace(" ", "")):
        return parse_gemini(data)
    # Shape-based fallback.
    sample = data[0] if isinstance(data, list) and data else data
    if isinstance(sample, dict) and "mapping" in sample:
        return parse_chatgpt(data)
    if isinstance(sample, dict) and ("safeHtmlItem" in sample or "header" in sample):
        return parse_gemini(data)
    return []


# ----------------------------------------------------------------- output
def slugify(text: str, limit: int = 48) -> str:
    slug = re.sub(r"[^\w\-]+", "-", text, flags=re.UNICODE).strip("-_")
    return (slug[:limit].strip("-") or "untitled")


def conversation_markdown(conv: Conversation, do_redact: bool) -> str:
    lines = [
        "---",
        f"source: {conv.source}",
        f"conversation_id: {conv.conversation_id}",
        f"title: {json.dumps(conv.title, ensure_ascii=False)}",
        f"created_at: {conv.created_at or ''}",
        f"updated_at: {conv.updated_at or ''}",
        f"content_hash: {conv.content_hash}",
        "---",
        "",
        f"# {conv.title}",
        "",
    ]
    hints = (conv.metadata or {}).get("profile_hints") or {}
    if hints:
        lines += ["## Profile hints from export", ""]
        for key, value in hints.items():
            lines += [f"### {key}", "", str(value), ""]
    for msg in conv.messages:
        content = redact(msg.content) if do_redact else msg.content
        lines += [f"## {msg.role}" + (f" · {msg.created_at}" if msg.created_at else ""), "", content, ""]
    return "\n".join(lines).rstrip() + "\n"


def import_exports(inputs: list[Path], output: Path, source: str, do_redact: bool) -> dict[str, Any]:
    output.mkdir(parents=True, exist_ok=True)
    manifest_path = output / "import-manifest.json"
    manifest: dict[str, Any] = {"schema_version": SCHEMA_VERSION, "conversations": {}}
    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    known: dict[str, Any] = manifest.setdefault("conversations", {})

    parsed: list[Conversation] = []
    files_seen: list[str] = []
    for item in inputs:
        for name, data in iter_json_payloads(item):
            convs = detect_and_parse(name, data, source)
            if convs:
                files_seen.append(name)
                parsed.extend(convs)

    # Dedupe within this run, keeping the longest version of a conversation.
    best: dict[str, Conversation] = {}
    for conv in parsed:
        key = f"{conv.source}:{conv.conversation_id}"
        if key not in best or len(conv.messages) > len(best[key].messages):
            best[key] = conv

    stats = {"parsed": len(parsed), "unique": len(best), "added": 0, "updated": 0, "skipped": 0, "messages": 0}
    index_entries: list[dict[str, Any]] = []
    for key, conv in sorted(best.items()):
        digest = conv.content_hash
        previous = known.get(key)
        month = (conv.created_at or "unknown")[:7]
        rel = Path("conversations") / conv.source / month / f"{slugify(conv.title)}--{conv.conversation_id[-8:]}.md"
        target = output / rel
        if previous and previous.get("content_hash") == digest and target.exists():
            stats["skipped"] += 1
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(conversation_markdown(conv, do_redact), encoding="utf-8")
            stats["updated" if previous else "added"] += 1
        known[key] = {
            "content_hash": digest,
            "path": str(rel),
            "title": conv.title,
            "source": conv.source,
            "created_at": conv.created_at,
            "updated_at": conv.updated_at,
            "message_count": len(conv.messages),
        }
        stats["messages"] += len(conv.messages)
        index_entries.append({"key": key, **known[key]})

    # Rewrite normalized JSONL from the full known set that exists on disk.
    # (Kept simple and deterministic; Markdown files are the human-readable source.)
    with (output / "conversations.jsonl").open("w", encoding="utf-8") as fh:
        for key, conv in sorted(best.items()):
            record = asdict(conv)
            record["content_hash"] = conv.content_hash
            if do_redact:
                for msg in record["messages"]:
                    msg["content"] = redact(msg["content"])
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")

    manifest["updated_at"] = datetime.now(timezone.utc).isoformat()
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (output / "index.json").write_text(
        json.dumps({"schema_version": SCHEMA_VERSION, "conversations": index_entries}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return {"ok": True, "files": files_seen, "output": str(output), **stats}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", action="append", required=True, help="Export ZIP/JSON/directory; repeat for multiple inputs")
    parser.add_argument("--output", required=True, help="Output library directory")
    parser.add_argument("--source", choices=["auto", "chatgpt", "gemini"], default="auto")
    parser.add_argument("--no-redact", action="store_true", help="Do not mask obvious API keys/passwords in output")
    args = parser.parse_args(argv)
    inputs = [Path(p).expanduser() for p in args.input]
    missing = [str(p) for p in inputs if not p.exists()]
    if missing:
        print(json.dumps({"ok": False, "error": f"Input not found: {missing}"}, ensure_ascii=False))
        return 2
    result = import_exports(inputs, Path(args.output).expanduser(), args.source, not args.no_redact)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["unique"] else 1


if __name__ == "__main__":
    sys.exit(main())
