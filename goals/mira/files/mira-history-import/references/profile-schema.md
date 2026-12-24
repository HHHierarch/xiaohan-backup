# User profile schema

`profile.json` shape:

```json
{
  "schema_version": 1,
  "generated_at": "2026-12-23T00:00:00Z",
  "sources": ["chatgpt", "gemini"],
  "facts": [
    {
      "id": "fact-001",
      "category": "identity | work | projects | preferences | relationships | goals | communication | timeline | other",
      "statement": "One durable fact, in the user's language.",
      "status": "current | historical | uncertain",
      "confidence": "high | medium | low",
      "evidence": [
        {
          "source": "chatgpt",
          "conversation_title": "…",
          "date": "2026-01-15",
          "quote": "Short quote from the user's own message."
        }
      ],
      "first_seen": "2026-01-15",
      "last_seen": "2026-12-01"
    }
  ],
  "conflicts": [
    {"topic": "…", "older": "…", "newer": "…", "resolution": "newer treated as current"}
  ]
}
```

## Extraction rules

- A fact must be durable and useful for future help. One-off questions ("how do I fix this error") are not facts; recurring projects, tools, preferences, and constraints are.
- Evidence quotes come from the user's messages only, kept short. Never quote credentials or secrets; note their existence instead.
- Confidence: high = stated explicitly or repeated; medium = strongly implied; low = inferred once. Low-confidence facts are shown to the user separately and never saved silently.
- Time matters: date every fact. A job, city, tool, or preference from two years ago is `historical` unless recent evidence confirms it.
- Sensitive attributes (health, politics, religion, sexuality, finances, exact location) only when explicitly stated and relevant. When in doubt, leave it out and let the user add it.
- `USER_PROFILE.md` mirrors `profile.json`: grouped by category, current facts first, then timeline/conflicts, then low-confidence items awaiting review.
