# mira-history-import

把 ChatGPT 与 Gemini 的历史记录导入 [Mira](https://mira.pro)，生成本地可搜索的对话库和带证据的用户画像。

## 它做什么

- 解析 ChatGPT 官方导出（`conversations.json` / 分片），只取保留的消息分支，并提取导出里的用户画像提示（custom instructions）。
- 解析 Gemini 的 Google Takeout 导出（`MyActivity.json`），把活动列表重组成会话，HTML 回答转 Markdown。
- 输出到本地目录：每段对话一个 Markdown、`conversations.jsonl` 统一格式、`index.json` + 内容哈希清单，重复导入只更新变化的部分。
- Skill 指导 Mira 里的智能体分批抽取用户事实（带来源、时间、原文证据、置信度），去重处理冲突，**经你确认后**才写入长期记忆。
- 全程本地解析，无网络请求；默认遮蔽明显的 API Key/密码。不需要、也不要提供账号密码或 Cookie。

## 安装到 Mira

任选一种：

1. **从 GitHub 装**（把本目录推到你的仓库后）：Mira → 设置 → 插件 → 添加 → 从 GitHub 装技能，填仓库地址。
2. **手动放**：把 `mira-history-import` 文件夹放到 `~/.mirasim/skills/`（全局，所有会话可用），或某个工作区的 `.mirasim/skills/`（仅该工作区）。
3. **命令行**：`mirasim ui-cli --port 4970 skill install --source https://github.com/<owner>/<repo> --scope global`

装好后在 Mira 输入框打 `/`，选 `mira-history-import`，或直接说「导入我的 ChatGPT 和 Gemini 历史记录」。

## 使用

1. 先导出（见 `references/export-guide.md`）：
   - ChatGPT：Settings → Data controls → Export data，下载 ZIP。
   - Gemini：Google Takeout → My Activity → Gemini Apps → JSON，下载 ZIP。
2. 把 ZIP 路径告诉 Mira 里的智能体，它会运行解析器并汇报导入统计。
3. 它给出画像草稿（冲突和低置信度单独列出），你确认/修改后才保存为 `USER_PROFILE.md` + `profile.json` 并合并进记忆文件。
4. 以后拿到新导出，重复第 2 步即可增量更新。

也可以单独跑解析器：

```bash
python3 scripts/import_history.py \
  --input ~/Downloads/chatgpt-export.zip \
  --input ~/Downloads/takeout.zip \
  --output ./user-history
```

## 已知限制

- Gemini 导出没有会话边界，重组靠链接和 30 分钟时间间隔，偶尔会拆错/并错；画像抽取不受大影响。
- 附件图片/文件不导入正文，只留占位标记。
- 导出是快照：之后的新对话要重新导出才能增量同步。ChatGPT/Gemini 都没有官方 API 能实时读取账号历史。
- 画像质量取决于抽取模型；所以每条事实都带证据和置信度，且必须经你确认。

## 测试

```bash
python3 tests/test_import_history.py
```

合成数据覆盖：ChatGPT 分支选取、画像提示提取、Gemini 分组与过滤、ZIP 导入、密钥遮蔽、增量跳过。
