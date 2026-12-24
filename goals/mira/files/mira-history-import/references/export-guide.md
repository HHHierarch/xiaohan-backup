# Export guide: ChatGPT & Gemini

Give these steps to the user. They download the files themselves; never ask for passwords, cookies, or codes.

## ChatGPT

1. Sign in at chatgpt.com (web or app).
2. Profile → **Settings → Data controls → Export data → Export**, then **Confirm export**.
3. Wait for the email/SMS notice (can take up to 7 days; usually much faster). The download link expires 24 hours after it arrives.
4. Download the ZIP and note its local path. Inside: `conversations.json`, or numbered shards like `conversations-000.json` on large accounts.

Notes:
- Personal Free/Go/Plus/Pro accounts can self-export. Business/Enterprise workspaces usually cannot; the workspace owner must help.
- Deleted conversations cannot be recovered by an export.

## Gemini

Gemini has no in-app "export all chats" button; history comes from Google Takeout, and only if Gemini Apps Activity was on.

1. Open takeout.google.com with the same Google account.
2. **Deselect all**, then tick **My Activity** (not the separate "Gemini" item — that exports Gems, not chats).
3. On the My Activity row: **All activity data included → Deselect all → tick Gemini Apps → OK**.
4. **Multiple formats** → change Activity records from HTML to **JSON** → OK.
5. **Next step → Create export**. Google emails a download link when ready.
6. In the ZIP, chats live at `Takeout/My Activity/Gemini Apps/MyActivity.json`.

Notes:
- `MyActivity.json` is a flat activity list, not threaded conversations. The importer reconstructs conversations from links and time gaps, so boundaries are approximate.
- Temporary chats, deleted chats, and chats from when activity saving was off are not included.
