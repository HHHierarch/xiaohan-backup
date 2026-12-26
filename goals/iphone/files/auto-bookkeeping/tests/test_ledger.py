#!/usr/bin/env python3
"""Synthetic events only. Run: python3 tests/test_ledger.py"""
import json
import sys
import tempfile
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from ledger import TZ, run  # noqa: E402

EVENTS = [
    # Same purchase: Alipay notification + bank SMS -> must dedupe to one.
    {"received_at": "2026-12-23T12:31:00+08:00", "subject": "[记账] alipay",
     "body": "支付宝-美团外卖 支付成功，金额28.50元。"},
    {"received_at": "2026-12-23T12:31:20+08:00", "subject": "[记账] sms",
     "body": "【招商银行】您尾号1234的信用卡12月23日12:31消费人民币28.50元，余额5,000.00元。"},
    # Screenshot backfill of the same bank SMS above -> duplicate, not a 2nd txn.
    {"received_at": "2026-12-23T12:31:00+08:00", "subject": "[记账] sms",
     "body": "【招商银行】您尾号1234的信用卡12月23日12:31消费人民币28.50元（截图补录）。"},
    # WeChat expense.
    {"received_at": "2026-12-23T09:05:00+08:00", "subject": "[记账] wechat",
     "body": "微信支付 向滴滴出行付款 16.00元。"},
    # Income.
    {"received_at": "2026-12-23T08:00:00+08:00", "subject": "[记账] sms",
     "body": "【招商银行】您尾号1234账户收入人民币12,000.00元，工资到账。"},
    # Fakes / non-transactions.
    {"received_at": "2026-12-23T10:00:00+08:00", "subject": "[记账] sms",
     "body": "您的验证码是123456，金额相关操作请勿泄露。"},
    {"received_at": "2026-12-23T11:00:00+08:00", "subject": "[记账] alipay",
     "body": "支付失败，余额不足，金额99.00元。"},
    {"received_at": "2026-12-23T11:30:00+08:00", "subject": "[记账] sms",
     "body": "【招商银行】您的信用卡账单已出，应还金额3,210.00元，还款日1月5日。"},
    {"received_at": "2026-12-23T13:00:00+08:00", "subject": "[记账] wechat",
     "body": "你有一笔消费，点击查看详情。"},
    # Credit-limit marketing ("可调至…回#99申领"): not a ¥56,000 expense.
    {"received_at": "2026-12-23T13:30:00+08:00", "subject": "[记账] sms",
     "body": "【招商银行】个人信用卡固定额度可调至56000元，如同意请于26年12月28日21点前回#99申领，以实际测评为准。拒收回#QG"},
    # Two same-amount fund purchases in one minute, each with a generic
    # reminder, plus one bank SMS: two transfers, not one and not five.
    {"received_at": "2026-12-23T14:00:01+08:00", "subject": "[记账] alipay",
     "body": "基金定投扣款成功消息通知 你的基金甲指数(QDII)A定投成功，定投金额为10.00元，定投受理结果预计将于2026-12-28确认。"},
    {"received_at": "2026-12-23T14:00:03+08:00", "subject": "[记账] alipay",
     "body": "基金定投扣款成功消息通知 你的基金乙指数(QDII)C定投成功，定投金额为10.00元，定投受理结果预计将于2026-12-28确认。"},
    {"received_at": "2026-12-23T14:00:02+08:00", "subject": "[记账] alipay",
     "body": "交易提醒 你有一笔10.00元的支出，点此查看详情。"},
    {"received_at": "2026-12-23T14:00:04+08:00", "subject": "[记账] alipay",
     "body": "交易提醒 你有一笔10.00元的支出，点此查看详情。"},
    {"received_at": "2026-12-23T14:00:05+08:00", "subject": "[记账] sms",
     "body": "【招商银行】您账户1234于12月23日14:00在支付宝-蚂蚁（杭州）基金销售有限公司快捷支付10.00元，余额4,990.00"},
    # Share confirmation for an earlier purchase: no cash moves, reject.
    {"received_at": "2026-12-23T14:05:00+08:00", "subject": "[记账] alipay",
     "body": "基金申购确认成功通知 你于2026-12-21买入甲指数(QDII)A基金已确认成功，确认金额9.99元，手续费0.01元"},
    # Confirmation failure: no cash moves yet, reject; the later refund
    # landing back in Yu'e Bao is a transfer in, not income.
    {"received_at": "2026-12-23T14:06:00+08:00", "subject": "[记账] alipay",
     "body": "基金申购确认失败消息通知 你于2026-12-21买入10.00元甲指数(QDII)A基金确认失败，资金将在1个工作日内退回你的余额宝账户"},
    {"received_at": "2026-12-23T14:07:00+08:00", "subject": "[记账] alipay",
     "body": "基金申购失败退款10.00元已退回余额宝账户"},
    # Generic Alipay reminder + bank SMS naming a pharma seller -> one
    # medical expense, not two and not 其他.
    {"received_at": "2026-12-23T16:35:15+08:00", "subject": "[记账] alipay",
     "body": "交易提醒\n你有一笔68.78元的支出，点此查看详情。"},
    {"received_at": "2026-12-23T16:35:15+08:00", "subject": "[记账] sms",
     "body": "【招商银行】您账户1234于12月23日16:35在支付宝-衡水佳梦医药销售有限公司快捷支付68.78元，余额4,921.22"},
    # Taillight purchase: generic reminder + SMS payee 万年春 -> shopping.
    {"received_at": "2026-12-23T16:46:56+08:00", "subject": "[记账] alipay",
     "body": "交易提醒\n你有一笔596.00元的支出，点击领取10个支付宝积分。"},
    {"received_at": "2026-12-23T16:46:56+08:00", "subject": "[记账] sms",
     "body": "【招商银行】您账户1234于12月23日16:46在支付宝-万年春快捷支付596.00元，余额4,325.22"},
    # Alipay-only notice naming the merchant before 有一笔: merchant is
    # 拼多多平台商户, not the amount phrase after it.
    {"received_at": "2026-12-23T16:26:19+08:00", "subject": "[记账] alipay",
     "body": "交易提醒\n你在拼多多平台商户有一笔5.94元的免密/自动扣款支付，点击领取10个支付宝积分。"},
]


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        src = tmp / "events.jsonl"
        src.write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in EVENTS), encoding="utf-8")
        result = run(src, tmp / "out", now=datetime(2026, 12, 23, 15, 0, tzinfo=TZ))
        assert result["ledger"] == 9, result
        assert result["duplicates"] == 7, result
        assert result["rejected"] == 7, result
        today = result["summary"]["today"]
        assert today["expense"] == 715.22 and today["income"] == 12000.00, today
        assert result["summary"]["month_by_category"]["餐饮"] == 28.50
        assert result["summary"]["month_by_category"]["医疗"] == 68.78
        assert result["summary"]["month_by_category"]["购物"] == 601.94
        merchants = {r["merchant"] for r in result["summary"]["recent"]}
        assert "拼多多平台商户" in merchants, merchants
        assert (tmp / "out" / "dashboard.html").exists()
    print("all tests passed")


if __name__ == "__main__":
    main()
