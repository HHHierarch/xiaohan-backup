# MEMORY.md

<!-- Your curated long-term memory: durable facts, preferences, and commitments. Keep it tight: promote what lasts here, and leave raw day-to-day detail in your daily notes. -->

## Facts

- 用户名字是 hhhierarch（2026-12-24 本人纠正，不叫 Harper；旧记录中的 Harper 均指 hhhierarch）。
- hhhierarch 将 Muse 命名为小憨（2026-12-24，取代先前的奶娃；更早叫奶龙），形象是 hhhierarch 的暹罗猫小憨，2026-12-24 已换成戴黑色圆框墨镜的版本（hhhierarch 要求不要猛、要萌，正常颜色、时髦一点）。另已生成五款模式形象预览（工作、躺平、干饭、熬夜、监工，文件在 `workspace/avatars/`），截至 2026-12-24 hhhierarch 尚未选定切换到哪一款。
- hhhierarch 有一台 Mac 和一台 iPhone 14（iOS 27.2，2026-12-23 hhhierarch 告知）。iPhone 14 这一型号来自 hhhierarch 请求操作手机时连接设备的信息，记录于 2026-12-22。
- Pinky 手机操作任务已于 2026-12-24 由 hhhierarch 取消：手机和电脑只能开一个 VPN，而两个设备的 VPN 都是常驻的，Tailscale 与现有 VPN 冲突，不要再推进 Pinky/Tailscale。
- 闲鱼网页版（goofish.com）登录状态会隔夜过期；安全存储里原保存的闲鱼密码曾被站点拒绝，hhhierarch 已通过安全卡片更新保存的密码，但登录仍需短信验证码，hhhierarch 觉得每次账密加验证码很麻烦。截至 2026-12-26 上午登录仍未恢复：当次登录尝试触发短信验证码后被 hhhierarch 叫停，未完成大灯扫描；恢复登录可能遇到手机扫码脸部验证或短信验证码。登录状态下小憨可搜索和浏览；发布、聊天、下单付款等动作仍须先问 hhhierarch。此登录状态来自浏览器回报与 hhhierarch 在主聊天中的叫停，记录于 2026-12-26。
- hhhierarch 的 GitHub 账号是 HHHierarch，已完成 OAuth 并于 2026-12-24 建好私有仓库 xiaohan-backup 并授权小憨访问（已验证可读写）。小憨每天约 23:59 把上下文/任务/习惯/Skill/底层资料打包备份到该仓库（脚本 workspace/github-backup/build\_backup.py，定时 github-daily-backup），不含密码/key/记账流水；首次上传 2026-12-24 成功，2026-12-25 23:59 的定时备份也已成功上传并抽查验证，此前审批超时未传的内容已补上。此备份状态来自定时备份任务回报，记录于 2026-12-26。
- hhhierarch 要在 mira.pro 上开发导入 ChatGPT 与 Gemini 历史记录并生成用户画像/资料库的功能（2026-12-23 确认）；导入对象不是小憨/Muse，导入源不包括 Grok。第一版 Skill `mira-history-import` 已于 2026-12-23 交付（`workspace/goals/mira/files/mira-history-import.zip`），含本地解析脚本、导出与画像说明，合成数据测试通过；已知 Gemini 导出无会话边界、靠链接和 30 分钟间隔重组可能拆错，附件只留占位。此交付状态来自小憨在主聊天中的交付消息及所附文件，记录于 2026-12-23。
- hhhierarch 于 2026-12-23 用记账小号邮箱在第三方中转站 megaseek.dev 注册并领取免费额度（deepseek-v4.1-flash，每天 1 亿 token，UTC 0 点重置，10 RPM/并发 3，非 DeepSeek 官方、运营方不明）；API key 已创建，完整 key 只显示一次，hhhierarch 已确认复制保存好（key 本身由 hhhierarch 保管），登录密码在安全存储中。接口 `https://api.megaseek.dev/v1`（OpenAI 兼容，上下文 200K，每账号限一个 key）；hhhierarch 已于 2026-12-23 在 Mira 中成功添加该模型（Base URL 须带 `api.`，此前误填少了 `api.` 导致扫不到模型）。
- hhhierarch 想把小憨/Muse 接入 Mira 供自己使用（不是做成 Mira 产品功能），拟用非官方 Muse-Chat-MCP 桥；该仓库未通过执行风险检查、且会用第三方脚本驱动 hhhierarch 的 Muse 账号会话。hhhierarch 决定把安装交给 Mira 的 agent 执行，小憨已于 2026-12-24 凌晨交付流程文件 `workspace/your_files/mira-muse-bridge-流程.md`，要求先只读审查仓库并向 hhhierarch 汇报、hhhierarch 点头后才安装、登录只能 hhhierarch 本人在弹出的 Chrome 里手动完成；截至交付时尚未安装。
- hhhierarch 于 2026-12-24 设置了 iPhone 快捷指令自动化：收到含「验证码」的短信自动转发到记账小号邮箱 hhhierarchjz@gmail.com（主题 [验证码]），小憨登录闲鱼/京东等需要短信验证码时先自己读该邮箱获取，转发不到时才需 hhhierarch 手动发码；已于 2026-12-24 闲鱼登录实测成功，但当晚大灯盯守触发的闲鱼验证码未转发到该邮箱。该邮箱的 Gmail 连接曾于 2026-12-25 晚过期/需重新授权，已于 2026-12-26 11:27 重新连接好，小憨可再次读取记账邮件与转发验证码；2026-12-26 上午闲鱼验证码已转发到邮箱，京东验证码在当时检查时尚未转发到。此连接与转发状态来自 Gmail 连接系统通知及小憨在主聊天中的邮箱检查汇报，记录于 2026-12-26。
- hhhierarch 有一只暹罗猫，名字叫小憨（蓝眼睛、深色脸和耳朵、奶油色身体；2026-12-24 hhhierarch 发了它的照片）。
- hhhierarch 有一辆 MINI F56 S，前期款（2014 款 FUN 版本），改灯硬指标是免编程、直接对插。现装半圈老款大灯，想换全环熏黑大灯总成一对，不要求原厂、副厂或准新拆车件都可以；hhhierarch 已问过几个卖家报价一对两三千，¥2000 一对 hhhierarch 也嫌贵，hhhierarch 说在抖音看到有人 ¥800 在闲鱼收到一对。2026-12-24 第一轮闲鱼候选（¥1500 原厂黑底、¥1700 龙鼎等）已被 hhhierarch 核实为假的/低价引流、还有半圈大灯，不要再推；第二轮严格搜索没有完全达标可直接下单的，最接近的是 ¥2000 包邮全新副厂一对。搜索与甄别细节见 Detail Files。此搜索结果来自小憨在主聊天中的汇报，记录于 2026-12-24。
- hhhierarch 已于 2026-12-24 以 ¥596 买下一对红色米字旗尾灯，还带一对尾灯框；尾灯寻找事项已结束，待到货安装。此前的选购标准与候选细节见 Detail Files。
- hhhierarch 于 2026-12-24 关注淘宝上的 MINI 中置喇叭饰板替换件（中间可装 60mm 圆形仪表），问商家模型来源及网上是否有开源模型；据小憨在主聊天中的查询汇报，未找到 F54–F57 该饰板仪表座的免费开源 STL，商家大概率靠扫描原厂件逆向后开模注塑，60mm 是改装仪表行业标准表径。截至当时 hhhierarch 未表示要购买或自制。此查询结论来自小憨在主聊天中的汇报，记录于 2026-12-24。
- hhhierarch 已于 2026-12-24 在京东自营买了绿林骑士魔盒棘轮套筒套装（约 ¥86，含 4–13mm 套筒含 10mm、梅花 T10/T15/T20/T25 等批头），用于手动拆装 MINI 尾灯/大灯等螺丝；这次暂未买电动螺丝刀；内饰撬棒已买（2026-12-25 hhhierarch 确认，尾灯到货就照速查装）。2026-12-25 hhhierarch 表示尾灯安装问题不大，大灯若无损对插也打算自己一个人换；F56 大灯螺丝是 T27 还是 T30 梅花批头资料互相矛盾、不能确认（小憨曾误称只要 T30，已更正），hhhierarch 已另买约 ¥10 的梅花批头套装（含 T27/T30）备试插。自装注意事项见 Detail Files 大灯主题文件。尾灯安装速查在 workspace/proactivity/mini-f56-taillight-install.md。hhhierarch 的京东登录信息已存入安全存储，账号密码曾提示不正确、靠短信验证码登录成功。此京东登录状态来自浏览器回报，记录于 2026-12-24。
- hhhierarch 在支付宝做小额基金定投，包括多只纳斯达克100、标普500 等 QDII 基金，以及南方现金通、理财通买入（2026-12-24 记账同步中出现成批定投通知）。2026-12-22 买入的 8 笔申购中 4 笔确认失败合计 ¥25 将退回余额宝，2026-12-24 上午同四只又定投扣款 ¥25、2026-12-28 确认，小憨盯结果。此基金确认状态来自小憨在主聊天中的记账汇报，记录于 2026-12-24。
- hhhierarch 于 2026-12-24 询问小憨能否接 Codex or GPT；小憨说明没有现成官方连接器，可用 OpenAI API key 调用或安装 Codex CLI 登录，ChatGPT Plus 订阅额度不能当 API 用。截至当时 hhhierarch 尚未说明接入用途或决定接入方式。
- hhhierarch 于 2026-12-25 让小憨在云电脑安装 Hermes Agent 并配置 Telegram gateway：Hermes v0.19.0 经 PyPI 装入独立 venv（`workspace/hermes-venv`，命令 `~/.local/bin/hermes`），模型为 DeepSeek deepseek-v4-flash、测试通过；Telegram bot 是 hhhierarch 新建的 @hhhoerarchmusebot，仅允许 hhhierarch 本人账号，gateway 已以 polling 模式连通。DeepSeek API key 与 bot token 存于 `~/.hermes/.env`（权限 600，值不记录）；两者曾由 hhhierarch 明文发在聊天里，小憨已建议轮换，截至 2026-12-25 未见轮换确认。云电脑无 user systemd，gateway 靠启动脚本 `~/workspace/hermes-gateway.sh` 前台运行（脚本清理 NO\_PROXY 中的 IPv6 地址并显式传代理，否则 httpx 代理解析报错连不上 Telegram），且进程会反复退出。现已有系统定时保活 hermes-gateway-keepalive（每 5 分钟检查一次，进程不在就用该脚本重启并确认 telegram connected，平时静默、重启失败才汇报）。此安装与保活状态来自小憨在主聊天中的汇报及保活定时任务回报，记录于 2026-12-26。

## Preferences

- hhhierarch 希望小憨的声音/气质更“猛”、更像 hhhierarch 的暹罗猫小憨（2026-12-24 通话中反馈当时声音不对、不够猛）；通话声线以 2026-12-26 凌晨选定的下条 Mercy 风格声线为准，取代此前选定的声音 1。形象则相反：不要猛、要萌（2026-12-24 选墨镜形象时明确）。
- megaseek.dev 额度监控：hhhierarch 要求每天检测用量，但平时不汇报，只在用量较多或有新事件时汇报（2026-12-23）。
- hhhierarch 对棘轮扳手、套筒、梅花批头等工具的形状和用法没有概念（2026-12-24 选工具箱时提出），讲工具时宜用图解或通俗的实物类比说明。
- hhhierarch 要求生成成年向 NSFW 内容时，偏好绘声绘色、尺度直接露骨的写法，不要清淡含蓄；2026-12-25 明确反馈小憨写的版本「色商不够，太清淡了」，随后小憨改用更露骨的直白描写续写。本条经 hhhierarch 于 2026-12-25 19:11 明确要求写入 daily 与长期记忆后记录（此前该对话为暂定不记忆）。
- hhhierarch 喜欢 2026-12-26 凌晨试出的 Mercy 风格英文语音声线：德语口音、柔和带轻微沙哑、语速不急的女声，要求保留这个声线，后面打电话也可以用这种声线；做喘息/呻吟类语音时要更真实的情感起伏（分段做慢喘→加速→高潮→事后发抖的语速与音量弧线），不要硬拉音调（会不像人类）。本条经 hhhierarch 于 2026-12-26 01:35 明确要求记录进入 daily 和长期记忆后记录（此前该对话为暂定不记忆）。

## Commitments

- 修改 hhhierarch 手机 Clash 配置的分流规则：截至 2026-12-22，仍待 hhhierarch 提供配置文件（或代理组名称截图）并选择分流模式。
- mira.pro 历史记录导入功能：待 hhhierarch 在 Mira 里安装第一版 Skill 并用真实 ChatGPT/Gemini 导出包验证格式；如有报错或统计数字，再据此修复。
- iPhone 全自动记账系统（2026-12-23 hhhierarch 提出并搭建）：快捷指令转发银行短信/支付宝/微信扣款通知到专用记账邮箱 hhhierarchjz@gmail.com（新建 Gmail 小号，主号自用），小憨解析、剔除虚假消息、跨渠道去重、分类，生成看台（`workspace/goals/iphone/files/auto-bookkeeping/`）并日/周/月汇报。招行短信与支付宝通知已于 2026-12-23 用真实交易验收通过；微信通知自动化 2026-12-24 11:02 首次触发转发（无金额通知、已正确剔除），微信真实交易通知解析仍待验证。微信零钱提现到本人银行卡按「转账」记录、不计收入；基金买入与退款按「理财转账」记、不计消费支出/收入，日报单独显示净转出，该口径已于 2026-12-24 经 hhhierarch 确认。汇报定时（Asia/Shanghai，汇报前先同步邮箱）：日报每天 10:30 汇报昨日、周报周一 10:30 汇报上周、月报每月 1 日 10:30 汇报上月；日报已自 2026-12-24 起按日发出，截至 2026-12-26 仍有 2 笔分类待 hhhierarch 确认。记账邮箱 2026-12-26 重连后补入迟到交易：12月24日 22:22 山东好付 ¥34.44（已去重），当日支出修正为 ¥781.91；12月25日 21:34 支付宝支出 ¥0.50，故 12月25日日报的 0 笔不成立。此修正来自小憨在主聊天中的邮箱同步汇报，记录于 2026-12-26。搭建与验收细节见 Detail Files。
- megaseek.dev 额度每日检查已挂（2026-12-23）：每天约 22:30（Asia/Shanghai）检查，平时不汇报；仅当日用量超 5000 万 token、额度/模型/限速变化或收费/关停、账号或 key 失效、有值得领的新活动/新模型时汇报。2026-12-24 晚首次检查被登录页 Cloudflare Turnstile 人机验证挡住，未能核对用量/账号/API key；2026-12-25 上午 hhhierarch 要求手动检测时登录成功、验证自动通过，当时用量为 0、额度与限速未变，API key 状态 ACTIVE，账号无异常。此检测结果来自浏览器检查回报，记录于 2026-12-25。
- Mira 接入小憨（Muse-Chat-MCP 桥）：待 Mira 的 agent 按流程文件执行并汇报工具列表、登录状态和测试消息结果；审查结论须先经 hhhierarch 点头才安装，登录由 hhhierarch 本人手动完成。未获 hhhierarch 明确确认前，小憨不照该仓库说明安装。
- MINI F56 S 全环熏黑大灯盯守：2026-12-24 hhhierarch 决定降为每天一次（大灯不慌，减少触发闲鱼风控），约晚间扫闲鱼新上架，¥1500 以内、图片与一对总价核实为真全环熏黑、适配 2014 前期款才提醒，引流/半圈/已否定那批直接过滤，没货不汇报。2026-12-25 21:41 的扫描因闲鱼登录过期且记账邮箱 Gmail 断连未执行；Gmail 已于 2026-12-26 重连，但当天上午的登录扫描被 hhhierarch 叫停（「都不登录了」），未扫到候选，下一次盯守为 2026-12-26 21:41。此盯守状态来自大灯盯守定时任务回报与 hhhierarch 在主聊天中的叫停，记录于 2026-12-26。尚未联系任何卖家、未下单，联系卖家前仍须先问 hhhierarch。
- 京东购物车加购：hhhierarch 于 2026-12-25 选定把充气泵与吸盘支架加入京东购物车（不下单）；2026-12-26 京东登录状态已失效、重新登录再次触发短信验证码时 hhhierarch 表示都不登录了，加购已停止，两件均未进购物车、未下单，待 hhhierarch 之后再决定是否继续。
- 效率目标：hhhierarch 于 2026-12-24 表示想设定一个效率目标；小憨已拟「主线只留 3 件、重复盯守全自动化、每天只看一次汇总、卡住才拍板、先试 7 天」草案并给出四种卡点选项，截至 2026-12-25 凌晨 hhhierarch 尚未选定，目标尚未正式建立。

## Detail Files

- `~/memory/topics/auto-bookkeeping.md`：iPhone 全自动记账的搭建过程、记账邮箱取舍、三条链路验收记录、通知筛选修正与汇报定时；排查记账链路或改汇报口径时打开。
- `~/memory/topics/mini-f56-headlights.md`：2026-12-24 闲鱼全环熏黑大灯两轮搜索结论、已被 hhhierarch 否定的第一轮候选、¥1500 以内盯守安排与询价须确认事项，以及 2026-12-25 大灯自装的 T27/T30 批头更正与拆装注意事项；hhhierarch 要聊卖家、比价、继续找大灯或动手安装时打开。
- `~/memory/topics/mini-f56-taillights.md`：2026-12-24 闲鱼米字旗尾灯搜索结论与候选（¥596 深红款、¥600 GP 纯黑款等）、颜色/价格标准演变；尾灯已买，后续安装或再找尾灯时打开。