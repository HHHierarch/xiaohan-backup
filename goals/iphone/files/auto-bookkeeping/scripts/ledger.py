#!/usr/bin/env python3
"""Parse forwarded payment notifications into a deduplicated ledger + dashboard.

Input: JSONL events, one per forwarded email:
  {"received_at": ISO8601, "subject": "...", "body": "...", "sender": "..."}
Output directory: ledger.jsonl, rejected.jsonl, dashboard.html, summary.json
Standard library only, no network.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

TZ = timezone(timedelta(hours=8))  # Asia/Shanghai (no DST)

# --- rejection: not a real, completed money movement -----------------------
REJECT_PATTERNS = [
    (r"验证码|动态口令|校验码", "verification_code"),
    (r"支付失败|付款失败|交易失败|扣款失败|余额不足", "failed_payment"),
    (r"待付款|待支付|未支付|请.*完成支付", "pending_payment"),
    (r"账单.*(已出|生成)|还款日|最低还款|应还金额", "bill_notice_not_transaction"),
    (r"额度.*(提升|调整|可调|调至|上调|下调)|可用额度为|授信|回#\d+申领", "credit_limit_notice"),
    (r"营销|优惠券|立减金|抽奖|红包雨", "marketing"),
    (r"登录|异地|安全提醒|风险提示", "security_notice"),
    # Fund share confirmation confirms an earlier purchase; no cash moves now.
    (r"基金申购确认|申购确认成功|基金.*已确认成功|赎回确认成功", "confirmation_not_cash_movement"),
]

AMOUNT_RE = re.compile(
    r"(?:人民币|RMB|CNY|¥|￥)?\s*([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{1,2})|[0-9]+(?:\.[0-9]{1,2})?)\s*元"
)
BALANCE_HINT = re.compile(r"(余额|可用额度|剩余额度|账户余额)[^\d]{0,6}$")
CARD_RE = re.compile(r"(?:尾号|卡号后四位|账户|卡号|卡)\s*\*?\s*(\d{4})")
TIME_RE = re.compile(r"(\d{1,2})月(\d{1,2})日\s*(\d{1,2}):(\d{2})")
MERCHANT_PATTERNS = [
    re.compile(r"你的基金(.+?)定投成功"),
    # "你在拼多多平台商户有一笔5.94元的免密/自动扣款支付" (Alipay notice)
    re.compile(r"你在([^，。；\n]{2,30}?)有一笔[0-9.,]+元"),
    re.compile(r"在([^，。；\s…]{2,30}?)(?:一网通支付)"),
    re.compile(r"支付宝[-—]([^，。；\s…]{2,24}?)(?:…|退款|退回|快捷支付|支付|消费|付款|$)"),
    re.compile(r"微信支付[-—]([^，。；\s…]{2,24}?)(?:…|退款|退回|快捷支付|支付|消费|付款|$)"),
    re.compile(r"(?:商户|商家|收款方|交易对方)[:：]?\s*([^，。；\n]{2,30})"),
    re.compile(r"(?:在|向)([^，。；\s\d]{2,24}?)(?:消费|支付|付款|购物)"),
]

CHANNEL_HINTS = [
    ("alipay", r"支付宝|Alipay"),
    ("wechat", r"微信支付|微信零钱|财付通"),
    ("bank_sms", r"银行|借记卡|信用卡|储蓄卡|尾号\d{4}"),
    ("apple_pay", r"Apple Pay|银联"),
]
DIRECTION_HINTS = [
    ("transfer", r"提现|零钱通转入|余额宝转入|银行卡转入"),
    ("income", r"收入|入账|到账|收款|工资|退款|退回|转入"),
    ("expense", r"支出|消费|支付|付款|扣款|转出|购物|缴费"),
    ("transfer", r"转账|提现|充值|还款"),
]

CATEGORY_RULES = [
    ("餐饮", r"美团|饿了么|餐厅|饭店|咖啡|奶茶|肯德基|麦当劳|星巴克|外卖|食堂|火锅|烧烤"),
    ("交通", r"滴滴|高德|地铁|公交|加油|停车|高速|铁路|12306|机票|航空|打车"),
    # 万年春: payee name for the 2026-12-24 MINI taillight purchase (¥596).
    ("购物", r"淘宝|天猫|京东|拼多多|闲鱼|超市|便利店|全家|罗森|711|商场|唯品会|万年春"),
    ("居住", r"房租|物业|水费|电费|燃气|宽带|话费|中国移动|中国联通|中国电信"),
    ("娱乐", r"电影|游戏|Steam|网易|腾讯视频|爱奇艺|B站|哔哩|音乐|会员"),
    ("医疗", r"医院|药房|药店|诊所|体检|医药|医疗"),
    ("学习", r"课程|培训|书店|教育|学费"),
    ("人情", r"红包|转账给|礼金"),
    ("理财", r"理财通|基金|余额宝|零钱通"),
]


def parse_time(text: str, received_at: datetime) -> datetime:
    m = TIME_RE.search(text)
    if m:
        month, day, hh, mm = (int(x) for x in m.groups())
        try:
            candidate = received_at.replace(month=month, day=day, hour=hh, minute=mm, second=0, microsecond=0)
            if candidate > received_at + timedelta(days=2):  # e.g. Dec txn seen in Jan
                candidate = candidate.replace(year=candidate.year - 1)
            return candidate
        except ValueError:
            pass
    return received_at


def extract_amount(text: str) -> float | None:
    candidates: list[tuple[int, float]] = []
    for m in AMOUNT_RE.finditer(text):
        before = text[max(0, m.start() - 12):m.start()]
        if BALANCE_HINT.search(before):
            continue  # balance/limit figure, not the transaction amount
        try:
            candidates.append((m.start(), float(m.group(1).replace(",", ""))))
        except ValueError:
            continue
    if not candidates:
        return None
    # Prefer an amount near an action word.
    for pos, value in candidates:
        window = text[max(0, pos - 16):pos + 24]
        if re.search(r"消费|支出|支付|付款|扣款|收入|入账|到账|退款|金额", window):
            return value
    return candidates[0][1]


def first_match(patterns, text, default):
    for value, pattern in patterns:
        if re.search(pattern, text):
            return value
    return default


def parse_event(event: dict[str, Any]) -> dict[str, Any]:
    subject = str(event.get("subject") or "")
    body = str(event.get("body") or "")
    text = f"{subject}\n{body}".strip()
    received = event.get("received_at")
    try:
        received_at = datetime.fromisoformat(str(received).replace("Z", "+00:00")).astimezone(TZ)
    except (TypeError, ValueError):
        received_at = datetime.now(TZ)

    for pattern, reason in REJECT_PATTERNS:
        if re.search(pattern, text):
            # A refund notice mentions 退款 and is real; bill/marketing checks above already ran.
            return {"status": "rejected", "reason": reason, "raw": text, "received_at": received_at.isoformat()}

    amount = extract_amount(text)
    if amount is None or amount <= 0:
        return {"status": "rejected", "reason": "no_amount", "raw": text, "received_at": received_at.isoformat()}

    direction = first_match(DIRECTION_HINTS, text, "expense")
    if re.search(r"退款|退回", text):
        direction = "income"
    merchant = ""
    for pattern in MERCHANT_PATTERNS:
        m = pattern.search(text)
        if m:
            merchant = m.group(1).strip(" -—:：")
            break
    category = "其他"
    for name, pattern in CATEGORY_RULES:
        if re.search(pattern, f"{merchant} {text}"):
            category = name
            break
    # Buying a fund moves money into an investment; it is not consumption,
    # and a fund refund is not income. Keep both out of expense/income totals.
    if re.search(r"定投成功|基金销售|理财通-|南方基金|基金[^，。；]*一网通支付|买入[^，。；]*基金"
                 r"|基金[^，。；\n]*(?:退款|退回|赎回)|赎回[^，。；\n]*到账", text):
        direction = "transfer"
        category = "理财"
    channel = ("bank_sms" if "sms" in subject.lower() else "alipay" if "alipay" in subject.lower()
               else "wechat" if "wechat" in subject.lower() else first_match(CHANNEL_HINTS, text, "unknown"))
    if re.search(r"你有一笔[0-9.,]+元的(支出|收入)", text):
        notice_kind = "generic_reminder"
    elif "定投成功" in text:
        notice_kind = "fund_notice"
    else:
        notice_kind = channel
    occurred = parse_time(text, received_at)
    card = CARD_RE.search(text)
    return {
        "status": "accepted",
        "occurred_at": occurred.isoformat(),
        "received_at": received_at.isoformat(),
        "amount": round(amount, 2),
        "direction": direction,
        "channel": channel,
        "merchant": merchant,
        "category": category,
        "card_last4": card.group(1) if card else None,
        "raw": text,
        "confidence": "high" if merchant else "medium",
        "notice_kind": notice_kind,
        "flow": "in" if direction == "income" or re.search(r"退款|退回|收款|到账|入账", text) else "out",
    }


GENERIC_MERCHANTS = ("基金销售有限公司", "基金销售")


def _specificity(rec: dict[str, Any]) -> int:
    """0 = named merchant/fund (anchor), 1 = generic fund seller, 2 = no merchant."""
    merchant = rec.get("merchant") or ""
    if not merchant:
        return 2
    if any(merchant.endswith(suffix) for suffix in GENERIC_MERCHANTS):
        return 1
    return 0


def dedupe(records: list[dict[str, Any]], window_minutes: int = 10) -> tuple[list[dict], list[dict]]:
    """Merge duplicate notices of one cash movement without collapsing distinct ones.

    One purchase can produce a generic Alipay reminder, a named fund notice and a
    bank SMS. Named records anchor first; a generic notice merges into a same-amount
    anchor within the window, at most one notice of each kind per anchor, so several
    same-amount fund purchases in the same minute stay separate.
    """
    accepted = sorted(
        (r for r in records if r["status"] == "accepted"),
        key=lambda r: (_specificity(r), r["occurred_at"]),
    )
    kept: list[dict] = []
    duplicates: list[dict] = []
    for rec in accepted:
        when = datetime.fromisoformat(rec["occurred_at"])
        match = None
        for existing in kept:
            gap = abs((when - datetime.fromisoformat(existing["occurred_at"])).total_seconds())
            if existing["amount"] != rec["amount"] or gap > window_minutes * 60:
                continue
            def raw_key(r):
                return hashlib.sha1(re.sub(r"\s+", "", r["raw"]).encode()).hexdigest()
            same_raw = raw_key(existing) == raw_key(rec)
            # A screenshot backfill and the real forwarded SMS describe one
            # movement even though both are bank_sms notices.
            def is_strong(other):
                if raw_key(other) == raw_key(rec):
                    return True
                other_gap = abs((when - datetime.fromisoformat(other["occurred_at"])).total_seconds())
                return (("补录" in other["raw"]) != ("补录" in rec["raw"])
                        and other.get("card_last4")
                        and other["card_last4"] == rec.get("card_last4") and other_gap <= 120)
            strong_duplicate = is_strong(existing) or any(
                is_strong(other) for other in existing.get("_absorbed", []))
            if not strong_duplicate and rec.get("notice_kind", rec["channel"]) in existing.get("_absorbed_kinds", set()):
                continue
            same_merchant = bool(existing.get("merchant")) and existing["merchant"] == rec.get("merchant")
            generic_side = _specificity(existing) > 0 or _specificity(rec) > 0
            # A generic reminder calls a fund purchase an "expense"; allow it to
            # merge into the transfer anchor. Otherwise directions must agree.
            direction_ok = existing["direction"] == rec["direction"] or "generic_reminder" in (
                existing.get("notice_kind"), rec.get("notice_kind"))
            if not direction_ok:
                continue
            # Money moving opposite ways is never one movement (e.g. a fund
            # refund landing minutes after a same-amount purchase).
            if existing.get("flow") != rec.get("flow"):
                continue
            # Two differently-named merchants on different channels are usually
            # one purchase (app name vs. bank's payee name) -- except two fund
            # notices, which are distinct funds even at the same amount/minute.
            named_pair = (existing["channel"] != rec["channel"]
                          and "fund_notice" not in (existing.get("notice_kind"), rec.get("notice_kind")))
            if strong_duplicate or same_merchant or generic_side or named_pair:
                match = existing
                break
        if match is None:
            rec["id"] = "txn-" + hashlib.sha1(
                f"{rec['occurred_at']}|{rec['amount']}|{rec['merchant']}|{rec['channel']}".encode()
            ).hexdigest()[:12]
            rec["sources"] = [rec["channel"]]
            rec["_absorbed_kinds"] = {rec.get("notice_kind", rec["channel"])}
            rec["_absorbed"] = []
            kept.append(rec)
        else:
            duplicates.append({**rec, "status": "duplicate", "duplicate_of": match["id"]})
            match["_absorbed_kinds"].add(rec.get("notice_kind", rec["channel"]))
            match.setdefault("_absorbed", []).append(rec)
            if rec["channel"] not in match["sources"]:
                match["sources"].append(rec["channel"])
            if not match.get("merchant") and rec.get("merchant"):
                match["merchant"] = rec["merchant"]
                match["category"] = rec["category"]
                match["confidence"] = "high"
    kept.sort(key=lambda r: r["occurred_at"])
    for rec in kept:
        rec.pop("_absorbed_kinds", None)
        rec.pop("_absorbed", None)
    return kept, duplicates

def summarize(ledger: list[dict], now: datetime) -> dict[str, Any]:
    def totals(records):
        expense = sum(r["amount"] for r in records if r["direction"] == "expense")
        income = sum(r["amount"] for r in records if r["direction"] == "income")
        return {"expense": round(expense, 2), "income": round(income, 2), "net": round(income - expense, 2), "count": len(records)}

    def in_range(start, end):
        return [r for r in ledger if start <= datetime.fromisoformat(r["occurred_at"]) < end]

    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today - timedelta(days=today.weekday())
    month_start = today.replace(day=1)
    by_category: dict[str, float] = defaultdict(float)
    by_channel: dict[str, float] = defaultdict(float)
    for r in in_range(month_start, today + timedelta(days=1)):
        if r["direction"] == "expense":
            by_category[r["category"]] += r["amount"]
            by_channel[r["channel"]] += r["amount"]
    trend = []
    for offset in range(6, -1, -1):
        day = today - timedelta(days=offset)
        recs = in_range(day, day + timedelta(days=1))
        trend.append({"date": day.strftime("%m-%d"), **totals(recs)})
    merchants: dict[str, float] = defaultdict(float)
    for r in in_range(month_start, today + timedelta(days=1)):
        if r["direction"] == "expense" and r.get("merchant"):
            merchants[r["merchant"]] += r["amount"]
    return {
        "generated_at": now.isoformat(),
        "trend_7d": trend,
        "month_top_merchants": {k: round(v, 2) for k, v in sorted(merchants.items(), key=lambda x: -x[1])[:5]},
        "today": totals(in_range(today, today + timedelta(days=1))),
        "week": totals(in_range(week_start, today + timedelta(days=1))),
        "month": totals(in_range(month_start, today + timedelta(days=1))),
        "month_by_category": {k: round(v, 2) for k, v in sorted(by_category.items(), key=lambda x: -x[1])},
        "month_by_channel": {k: round(v, 2) for k, v in sorted(by_channel.items(), key=lambda x: -x[1])},
        "recent": sorted(ledger, key=lambda r: r["occurred_at"], reverse=True)[:20],
    }


CHANNEL_NAMES = {"bank_sms": "银行短信", "alipay": "支付宝", "wechat": "微信", "apple_pay": "Apple Pay", "unknown": "未知"}


def dashboard_html(summary: dict[str, Any]) -> str:
    def card(title, data):
        return (f"<section><h2>{title}</h2><p class='big'>支出 ¥{data['expense']:,.2f}</p>"
                f"<p>收入 ¥{data['income']:,.2f} · 净额 ¥{data['net']:,.2f} · {data['count']} 笔</p></section>")

    def bars(items, names=None):
        if not items:
            return "<p class='muted'>暂无数据</p>"
        peak = max(items.values()) or 1
        rows = ""
        for key, value in items.items():
            label = (names or {}).get(key, key)
            rows += (f"<div class='bar-row'><span>{html.escape(str(label))}</span>"
                     f"<div class='bar'><i style='width:{value / peak * 100:.1f}%'></i></div>"
                     f"<b>¥{value:,.2f}</b></div>")
        return rows

    trend = summary.get("trend_7d", [])
    peak = max((d["expense"] for d in trend), default=0) or 1
    trend_html = "".join(
        f"<div class='day'><div class='col' style='height:{max(d['expense'] / peak * 100, 2):.1f}%'></div>"
        f"<small>{d['date']}</small><small>¥{d['expense']:,.0f}</small></div>" for d in trend)
    alerts = summary.get("alerts", {})
    rows = "".join(
        f"<tr><td>{r['occurred_at'][:16].replace('T', ' ')}</td><td>{html.escape(r.get('merchant') or '—')}</td>"
        f"<td>{html.escape(r['category'])}</td><td>{html.escape(CHANNEL_NAMES.get(r['channel'], r['channel']))}</td>"
        f"<td class='{'out' if r['direction'] == 'expense' else 'in' if r['direction'] == 'income' else 'muted'}'>"
        f"{'-' if r['direction'] == 'expense' else '+' if r['direction'] == 'income' else '⇄+' if r.get('flow') == 'in' else '⇄-'}¥{r['amount']:,.2f}</td></tr>"
        for r in summary["recent"])
    return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>记账看台</title><style>
body{{font-family:-apple-system,'PingFang SC',sans-serif;margin:20px;color:#1c1c1e;background:#f6f6f8}}
main{{max-width:920px;margin:auto}} .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px}}
section,.panel{{background:#fff;border-radius:16px;padding:16px;margin:12px 0}} .big{{font-size:28px;font-weight:700;margin:6px 0}}
table{{width:100%;border-collapse:collapse}} td,th{{padding:10px 8px;border-bottom:1px solid #eee;text-align:left}}
.out{{color:#c0392b}} .in{{color:#1e8449}} .muted{{color:#888}}
.bar-row{{display:grid;grid-template-columns:110px 1fr 90px;gap:10px;align-items:center;margin:8px 0}}
.bar{{background:#eee;border-radius:6px;height:12px}} .bar i{{display:block;height:100%;background:#4a7dff;border-radius:6px}}
.trend{{display:flex;gap:10px;align-items:flex-end;height:150px}}
.day{{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;gap:4px}}
.col{{width:70%;background:#ffb020;border-radius:6px 6px 0 0;min-height:3px}}
</style><main><h1>记账看台</h1><p class="muted">更新于 {summary['generated_at'][:19].replace('T', ' ')} ·
已剔除虚假/非交易 {alerts.get('rejected', 0)} 条 · 合并重复 {alerts.get('duplicates_merged', 0)} 条 ·
待确认 {alerts.get('low_confidence', 0)} 条</p>
<div class="grid">{card('今日', summary['today'])}{card('本周', summary['week'])}{card('本月', summary['month'])}</div>
<div class="panel"><h2>近 7 天支出</h2><div class="trend">{trend_html}</div></div>
<div class="grid"><section><h2>本月分类支出</h2>{bars(summary['month_by_category'])}</section>
<section><h2>本月渠道支出</h2>{bars(summary['month_by_channel'], CHANNEL_NAMES)}</section></div>
<div class="panel"><h2>本月商户 Top 5</h2>{bars(summary.get('month_top_merchants', {}))}</div>
<div class="panel"><h2>最近交易</h2><table><tr><th>时间</th><th>商户</th><th>分类</th><th>渠道</th><th>金额</th></tr>{rows}</table></div>
</main></html>"""


def run(input_path: Path, output: Path, now: datetime | None = None) -> dict[str, Any]:
    now = now or datetime.now(TZ)
    events = [json.loads(line) for line in input_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    parsed = [parse_event(e) for e in events]
    ledger, duplicates = dedupe(parsed)
    rejected = [r for r in parsed if r["status"] == "rejected"]
    output.mkdir(parents=True, exist_ok=True)
    (output / "ledger.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in ledger), encoding="utf-8")
    (output / "rejected.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rejected + duplicates), encoding="utf-8")
    summary = summarize(ledger, now)
    summary["alerts"] = {"rejected": len(rejected), "duplicates_merged": len(duplicates),
                         "low_confidence": sum(1 for r in ledger if r.get("confidence") != "high")}
    (output / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    (output / "dashboard.html").write_text(dashboard_html(summary), encoding="utf-8")
    return {"events": len(events), "ledger": len(ledger), "duplicates": len(duplicates),
            "rejected": len(rejected), "summary": summary}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="JSONL of forwarded emails")
    parser.add_argument("--output", required=True, help="Output directory")
    args = parser.parse_args()
    result = run(Path(args.input), Path(args.output))
    print(json.dumps({k: v for k, v in result.items() if k != "summary"}, ensure_ascii=False))
    print(json.dumps({k: result["summary"][k] for k in ("today", "week", "month")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
