# Hermes Agent 与 Telegram gateway

Goal ID: goal_517543771aeb
Goal slug: hermes-agent-telegram-gateway

## Description
Hermes Agent 已装在云电脑并配置 DeepSeek 模型，Telegram bot @hhhoerarchmusebot 的 gateway 以 polling 模式运行。Gateway 进程会反复退出，现由每5分钟一次的保活定时任务检查并自动重启，平时静默、重启失败才汇报。
