#!/usr/bin/env python3
"""Synthetic tests: no real user data. Run: python3 -m pytest tests/  (or plain python3)."""
import json
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from import_history import import_exports, parse_chatgpt, parse_gemini  # noqa: E402

CHATGPT = [
    {
        "id": "conv-1",
        "title": "Mira 项目",
        "create_time": 1767225600,
        "update_time": 1767229200,
        "current_node": "n3",
        "mapping": {
            "n0": {"id": "n0", "parent": None, "message": {"id": "m0", "author": {"role": "system"}, "create_time": 1767225600,
                   "content": {"content_type": "user_editable_context", "user_profile": "Harper, 产品经理", "user_instructions": "回答简洁"}}},
            "n1": {"id": "n1", "parent": "n0", "message": {"id": "m1", "author": {"role": "user"}, "create_time": 1767225660,
                   "content": {"content_type": "text", "parts": ["我在做 Mira，喜欢简洁回答。key 是 [REDACTED]"]}}},
            "n2": {"id": "n2", "parent": "n1", "message": {"id": "m2", "author": {"role": "assistant"}, "create_time": 1767225720,
                   "content": {"content_type": "text", "parts": ["好的。"]}}},
            # Edited branch that is NOT on the kept path:
            "nX": {"id": "nX", "parent": "n1", "message": {"id": "mX", "author": {"role": "assistant"}, "create_time": 1767225730,
                   "content": {"content_type": "text", "parts": ["这条被编辑掉，不应出现"]}}},
            "n3": {"id": "n3", "parent": "n2", "message": {"id": "m3", "author": {"role": "user"}, "create_time": 1767225800,
                   "content": {"content_type": "text", "parts": ["继续"]}}},
        },
    }
]

GEMINI = [
    {"header": "Gemini Apps", "title": "Prompted 帮我想个产品名", "time": "2026-01-02T10:00:00Z",
     "products": ["Gemini Apps"], "safeHtmlItem": [{"html": "<p>可以叫 <b>Mira</b>。</p><pre><code>print(1)</code></pre>"}]},
    {"header": "Gemini Apps", "title": "Prompted 再想三个", "time": "2026-01-02T10:05:00Z",
     "products": ["Gemini Apps"], "safeHtmlItem": [{"html": "<p>A、B、C</p>"}]},
    {"header": "Gemini Apps", "title": "Prompted 另一天的问题", "time": "2026-01-05T09:00:00Z",
     "products": ["Gemini Apps"], "safeHtmlItem": [{"html": "<p>答案</p>"}]},
    {"header": "Search", "title": "Searched for weather", "time": "2026-01-05T09:01:00Z", "products": ["Search"]},
]


def test_chatgpt_kept_branch_and_hints():
    convs = parse_chatgpt(CHATGPT)
    assert len(convs) == 1
    texts = [m.content for m in convs[0].messages]
    assert texts[0].startswith("我在做 Mira")
    assert not any("不应出现" in t for t in texts)
    assert convs[0].metadata["profile_hints"]["user_profile"] == "Harper, 产品经理"


def test_gemini_grouping_and_filter():
    convs = parse_gemini(GEMINI)
    assert len(convs) == 2  # 30-min gap grouping; Search item filtered out
    assert convs[0].messages[1].content.startswith("可以叫")
    assert "```" in convs[0].messages[1].content


def test_import_zip_redact_and_incremental():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        zpath = tmp / "export.zip"
        with zipfile.ZipFile(zpath, "w") as z:
            z.writestr("conversations.json", json.dumps(CHATGPT, ensure_ascii=False))
            z.writestr("Takeout/My Activity/Gemini Apps/MyActivity.json", json.dumps(GEMINI, ensure_ascii=False))
        out = tmp / "library"
        first = import_exports([zpath], out, "auto", True)
        assert first["unique"] == 3 and first["added"] == 3
        md = next((out / "conversations" / "chatgpt").rglob("*.md")).read_text(encoding="utf-8")
        assert "sk-test" not in md and "[REDACTED_API_KEY]" in md
        second = import_exports([zpath], out, "auto", True)
        assert second["skipped"] == 3 and second["added"] == 0


if __name__ == "__main__":
    test_chatgpt_kept_branch_and_hints()
    test_gemini_grouping_and_filter()
    test_import_zip_redact_and_incremental()
    print("all tests passed")
