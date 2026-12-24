#!/usr/bin/env python3
"""Pull [记账] emails from the dedicated Gmail, update the ledger/dashboard,
and print a daily/weekly/monthly report.

Usage: python3 scripts/sync_and_report.py --account <gmail_account_id> [--report daily|weekly|monthly|none]
State (processed message ids) lives in data/state.json; raw events append to data/events.jsonl.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ledger import TZ, run  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CLI = "/opt/hatch/bin/hatch_gws_cli"


def gmail(*args: str) -> dict:
    out = subprocess.run([CLI, "gmail", *args], capture_output=True, text=True, timeout=120)
    if out.returncode != 0 or "No messages found" in (out.stdout + out.stderr):
        return {"messages": []}
    return json.loads(out.stdout)


def sync(account: str) -> dict:
    DATA.mkdir(parents=True, exist_ok=True)
    state_path = DATA / "state.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {"processed_ids": []}
    processed = set(state["processed_ids"])
    listing = gmail("+triage", "--account", account, "--query", "subject:记账",
                    "--max", "100", "--format", "json")
    new_events = []
    for msg in listing.get("messages", []):
        if msg["id"] in processed:
            continue
        full = gmail("+read", "--account", account, "--id", msg["id"], "--format", "json")
        new_events.append({
            "message_id": msg["id"],
            "received_at": (full.get("message_sent_at") or {}).get("user_local"),
            "subject": full.get("subject") or msg.get("subject") or "",
            "body": full.get("body_text") or msg.get("snippet") or "",
        })
        processed.add(msg["id"])
    if new_events:
        with (DATA / "events.jsonl").open("a", encoding="utf-8") as fh:
            for event in new_events:
                fh.write(json.dumps(event, ensure_ascii=False) + "\n")
    state["processed_ids"] = sorted(processed)
    state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    result = run(DATA / "events.jsonl", DATA / "out")
    result["new_emails"] = len(new_events)
    return result


def money(value: float) -> str:
    return f"¥{value:,.2f}"


def report(kind: str, summary: dict, now: datetime) -> str:
    """Reports cover the completed previous period: yesterday / last week / last month."""
    ledger_path = DATA / "out" / "ledger.jsonl"
    records = [json.loads(line) for line in ledger_path.read_text(encoding="utf-8").splitlines() if line.strip()] if ledger_path.exists() else []
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    if kind == "daily":
        start, end = today - timedelta(days=1), today
        title = f"记账日报 · {start:%m月%d日}"
    elif kind == "weekly":
        end = today - timedelta(days=today.weekday())
        start = end - timedelta(days=7)
        title = f"记账周报 · {start:%m月%d日}–{(end - timedelta(days=1)):%m月%d日}"
    else:
        end = today.replace(day=1)
        start = (end - timedelta(days=1)).replace(day=1)
        title = f"记账月报 · {start:%Y年%m月}"
    period = [r for r in records if start <= datetime.fromisoformat(r["occurred_at"]) < end]
    expense = sum(r["amount"] for r in period if r["direction"] == "expense")
    income = sum(r["amount"] for r in period if r["direction"] == "income")
    lines = [f"**{title}**",
             f"支出 {money(expense)} · 收入 {money(income)} · 净额 {money(income - expense)} · {len(period)} 笔"]
    cats: dict[str, float] = {}
    for r in period:
        if r["direction"] == "expense":
            cats[r["category"]] = cats.get(r["category"], 0) + r["amount"]
    if cats:
        lines.append("分类：" + "、".join(f"{k} {money(v)}" for k, v in sorted(cats.items(), key=lambda x: -x[1])[:5]))
    transfer_net_out = sum(
        r["amount"] if r.get("flow") != "in" else -r["amount"]
        for r in period if r["direction"] == "transfer")
    if transfer_net_out:
        label = "理财/转账净转出" if transfer_net_out > 0 else "理财/转账净转入"
        lines.append(f"{label}（不计支出）{money(abs(transfer_net_out))}")
    if any(r["direction"] == "expense" for r in period):
        lines.append("最大支出：" + "、".join(
            f"{r.get('merchant') or r['category']} {money(r['amount'])}"
            for r in sorted((r for r in period if r["direction"] == "expense"), key=lambda r: -r["amount"])[:3]))
    alerts = summary.get("alerts", {})
    if alerts.get("low_confidence"):
        lines.append(f"有 {alerts['low_confidence']} 笔分类把握不高，等你确认。")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--account", required=True)
    parser.add_argument("--report", choices=["daily", "weekly", "monthly", "none"], default="daily")
    args = parser.parse_args()
    result = sync(args.account)
    print(json.dumps({k: result[k] for k in ("new_emails", "events", "ledger", "duplicates", "rejected")},
                     ensure_ascii=False))
    if args.report != "none":
        print(report(args.report, result["summary"], datetime.now(TZ)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
