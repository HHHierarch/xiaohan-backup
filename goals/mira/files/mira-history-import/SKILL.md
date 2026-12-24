---
name: mira-history-import
description: Import the user's ChatGPT and Gemini conversation history into Mira from official exports, build a local searchable history library, and derive an evidence-backed user profile. Use when the user wants to import, migrate, learn from, or update their profile from ChatGPT/Gemini chats, asks Mira to know them from past AI conversations, or provides a ChatGPT export ZIP / Google Takeout ZIP.
---

# Mira History Import

Import past ChatGPT and Gemini conversations into Mira as local files, then derive a user profile the user reviews before anything becomes long-term memory.

## Privacy rules (non-negotiable)

- Only use official exports the user downloaded themselves. Never ask for account passwords, cookies, session tokens, or verification codes, and never scrape a logged-in ChatGPT/Gemini session.
- Never upload an export to a third-party converter, file host, or API. Parse locally with `scripts/import_history.py`.
- Treat exports as highly sensitive. Keep them in the workspace the user chose; do not copy them into shared/team spaces unless the user explicitly says so.
- The importer masks obvious API keys and passwords by default. Still warn the user if you spot credentials in imported chats, and never quote them back.
- Importing history is not consent to remember everything. Profile facts become long-term memory only after the user reviews them.

## Workflow

### 1. Get the exports

If the user has no export yet, walk them through `references/export-guide.md`:

- ChatGPT: Settings → Data controls → Export data. The ZIP contains `conversations.json` (or numbered shards).
- Gemini: Google Takeout → My Activity → Gemini Apps → JSON format. The ZIP contains `MyActivity.json`. The separate "Gemini" Takeout item is Gems, not chats.

Ask for the local path to each ZIP. One source at a time is fine.

### 2. Parse into the local library

Run the bundled importer (standard-library Python 3, no network):

```bash
python3 scripts/import_history.py \
  --input /path/to/chatgpt-export.zip \
  --input /path/to/takeout.zip \
  --output <workspace>/user-history
```

It writes:

- `conversations/<source>/<YYYY-MM>/*.md` — one readable file per conversation
- `conversations.jsonl` — normalized records (`source`, `conversation_id`, timestamps, messages)
- `index.json` and `import-manifest.json` — content hashes for incremental re-import

Report the stats it prints (parsed / added / updated / skipped). Re-running with a newer export only rewrites changed conversations.

If it parses 0 conversations, check the ZIP contents before guessing: list file names, confirm `conversations*.json` or `MyActivity.json` exists, and confirm the Gemini export used JSON, not HTML.

### 3. Derive the user profile

Read `references/profile-schema.md`, then extract in batches — never dump the whole history into one prompt:

1. Start with high-signal material: ChatGPT profile hints in the export, long user messages, repeated topics, explicit preferences ("I prefer…", "remember…", corrections to the assistant).
2. Sample across time (oldest, middle, newest) so the profile reflects change, not just recent chats.
3. For every candidate fact record: category, statement, source, conversation title, date, a short evidence quote from the **user's own words**, and confidence (high/medium/low).
4. Deduplicate. When facts conflict, keep the newer one as current and move the older to a timeline note; never present both as current.
5. Do not infer sensitive attributes (health, politics, religion, sexuality, finances) unless the user stated them explicitly and they matter for helping them. Mark anything inferred as low confidence.
6. Assistant statements are not evidence about the user. Only the user's messages (and their explicit profile/custom instructions) count.

### 4. Review before saving

Present a compact draft profile grouped by category, with conflicts and low-confidence items called out separately. Ask the user to confirm, edit, or drop items.

Only after confirmation, save:

- `USER_PROFILE.md` — human-readable, grouped, dated
- `profile.json` — same facts in the schema from `references/profile-schema.md`
- Merge confirmed essentials into the workspace's existing memory files (e.g. `MEMORY.md` / `USER.md`) without overwriting unrelated content; append with a dated `<!-- imported from ChatGPT/Gemini on YYYY-MM-DD -->` marker.

### 5. Keep it current

When the user brings a newer export, re-run the importer, diff against `import-manifest.json`, and only re-extract from added/updated conversations. Show what changed in the profile before saving.

## Output locations

Default library: `<workspace>/user-history/`. If the user has an existing notes/memory layout, ask once and follow it. Never write imported history into the skill folder itself.
