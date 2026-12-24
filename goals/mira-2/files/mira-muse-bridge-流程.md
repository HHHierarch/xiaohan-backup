# 把 Muse（奶娃）接入 Mira 的流程

> 把这份文件发给 Mira 里的 agent，让它照着做。目标：在这台 Mac 上装好社区项目 Muse-Chat-MCP（https://github.com/duclm1x1/Muse-Chat-MCP），把它作为 MCP server 加进 Mira，这样 Mira 里的 agent 就能通过它调用 Muse。

## 背景（先读完再动手）

- Muse 没有公开 API。这个项目的做法是：用 Playwright 驱动一个真实的、已登录 muse.ai 的 Chrome，在网页聊天框里打字、读回复，再包装成 MCP 工具（muse_chat 等）和一个 OpenAI 兼容接口。
- 这是非官方工具，驱动的是机主本人的 Muse 账号。机主已知情并同意。
- 前置条件：Mac 上有 Node.js ≥ 18、Google Chrome；机主有可用的 Muse 账号。

## 安全红线（任何一步违反就停下来问机主）

1. 安装前先只读审查仓库：package.json 的 scripts 里有没有 preinstall/postinstall 之类会自动执行的脚本；仓库里有没有 .githooks 或会改 git 配置的东西；代码里有没有把数据发到 muse.ai 以外域名的网络请求。审查结论先汇报给机主，机主确认后再安装。
2. 不要把机主的账号密码、验证码、API key 写进任何文件或聊天记录。登录只能由机主本人在弹出的 Chrome 窗口里手动完成。
3. 不要修改机主日常使用的 Chrome 配置；这个项目用它自己的独立浏览器配置目录。
4. 不要为了让它跑通去关系统安全设置（Gatekeeper、SIP 等）。
5. 只在本机使用，不要把它的 HTTP 接口暴露到局域网或公网（不要改监听地址、不要做端口转发）。

## 步骤

### 第 1 步：审查
按上面红线第 1 条审查仓库，把结论（自动脚本、hooks、外发请求）汇报给机主，等机主说继续。

### 第 2 步：下载与安装
- 把仓库克隆到机主指定的目录（建议 ~/tools/ 下，没有就新建）。
- 按仓库 README 的 Install 一节装依赖。它只依赖 playwright-core，不会下载浏览器。
- 如果安装过程报错或要装 README 没提的东西，停下来汇报，不要自行加装。

### 第 3 步：首次登录
- 按 README 的 First run 一节运行自检，它会打开一个 Chrome 窗口到 muse.ai。
- 提醒机主本人在这个窗口里登录自己的 Meta 账号。不要代填任何凭据。
- 登录后确认自检输出显示已登录状态，再关掉自检。

### 第 4 步：接入 Mira
- 在 Mira 的 Settings › Plugins › Add 里添加自定义 MCP server，类型为本地命令（stdio）。
- 启动命令按 README 的 MCP 一节填写：用 node 运行仓库目录下的 server 入口文件，路径用绝对路径。
- 如果 Mira 要求填环境变量，按 README 里 Claude Desktop 示例的写法，把浏览器配置目录指向仓库内的专用目录（绝对路径）。
- 保存后确认 Mira 能列出它的工具（muse_status、muse_chat 等）。

### 第 5 步：验收测试
1. 先调用 muse_status，确认返回已登录。
2. 再调用 muse_chat 发一条简单消息（比如「回复两个字：收到」），确认能拿到回复。
3. 把测试结果汇报给机主。失败就把错误原文贴出来，不要反复重试超过 3 次。

## 日常使用与维护须知

- 调用 muse_chat 会消耗机主 Muse 账号的额度，且回复速度就是网页聊天的速度，不要拿它跑高频批量任务。
- Muse 网页改版可能让它失效；失效时先看仓库有没有更新，不要自行改它的选择器代码，汇报给机主决定。
- 想停用时：在 Mira 里禁用/移除这个 MCP server，并删除仓库目录下的浏览器配置目录（里面存着登录会话），这样会话就作废了。
- 这个桥只供机主个人使用，不要做成对外产品功能。

## 完成标准

Mira 里能看到该 MCP server 的工具列表，muse_status 显示已登录，muse_chat 测试消息有正常回复。把这三项结果汇报给机主即算完成。
