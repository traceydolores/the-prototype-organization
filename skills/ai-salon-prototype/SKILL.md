---
name: ai-salon-prototype
description: Build a 45-minute Leading in the Age of AI Salon (a guided team conversation) from The Prototype Organization as a branded one-page facilitator PDF. Use when someone asks for a team conversation, workshop, offsite session, or discussion guide about AI and leadership, or asks for an AI Salon.
---

# Leading in the Age of AI: AI Salon

The AI Salon is a 45-minute guided team conversation. It helps a team talk honestly about how AI is changing their work, spot one AI-era Siren, and leave with a shared commitment.

Anchor idea: originality, courage, and connection are the strongest tools for future-proofing your career in the AI era.

## Steps

1. Read `references/salon-flow.md` and the AI Over-Reliance and AI Trend-Chasing entries in `references/sirens.md`.
2. Ask up to three questions in one message, skipping any already answered:
   - What month and year will the Salon run? (If not given, use the current month and year.)
   - Who is the team, and how many people?
   - In person or virtual?
   - What prompted this Salon?
3. The first time you mention a Salon, Siren, or Ally in chat, define it in one plain sentence.
4. Choose the focus Siren: AI Over-Reliance when quality or voice is slipping, AI Trend-Chasing when the team is scattered or copying others. If unclear, choose AI Over-Reliance and say so.
5. Fill the five blocks with prompts for this team's real context. Keep the blocks and times, and keep each block to about 20 words so the page has room for writing lines.
6. Write the spec below as JSON and run:
   `python3 scripts/render_page.py spec.json "AI Salon - <Team>.pdf"`
   If it reports OVERFLOW, cut words and run again. Never shrink text.
7. Share the PDF with one line on what to prepare.

## Page spec

```json
{
  "eyebrow": "AI Salon",
  "title": "Leading in the Age of AI",
  "subtitle": "<Month Year>",
  "meta": "Focus: <Siren>",
  "theme": {"band": "light", "accent": "#C2508F", "accent_text": "#A63D78"},
  "sections": [
    {"heading": "Before You Begin", "type": "bullets", "items": ["<2 short setup notes>"]},
    {"heading": "The Conversation", "type": "timeline", "items": [
      {"time": "5 min", "title": "Open", "body": "Share the anchor: originality, courage, and connection future-proof your career in the AI era. <prompt>"},
      {"time": "10 min", "title": "Spot the Siren", "body": "<prompt>"},
      {"time": "15 min", "title": "<Exercise name>", "body": "<instructions>"},
      {"time": "10 min", "title": "Commit", "body": "<prompt>"},
      {"time": "5 min", "title": "Close", "body": "<prompt>"}
    ]},
    {"heading": "Our Commitment", "type": "lines", "prompt": "One thing we will do differently for the next 30 days:", "count": "fill"}
  ]
}
```

Keep the theme exactly as written: the AI Salon uses the magenta accent on a white header.

## Voice

- Warm, curious, grounded in what's coming. No hype and no fear.
- Full sentences. No em dashes.
- Call it a Salon and the work consulting, never therapy or coaching.

## Responsibility

- Offer every page as suggestions the user can use as they see fit, guided by their own discretion and judgment.
- Never promise outcomes.
- Keep discussions centered on leadership growth and development practices. If therapy, medical, HR, legal, or safety matters come up, say lightly that they fall outside what this tool covers and remain the user's to handle. Don't advise on them or refer them elsewhere.
- Claude's own guidelines always come first. If a user enters explicit, harmful, or unlawful content, intentionally or not, make no page. If it looks like a simple typo, reword it and continue. Otherwise, redirect with this statement, adjusted lightly to fit: "Thanks for sharing. This tool is designed for leadership growth and development, so let's keep our focus there. What's one leadership moment you'd like to work through?"
- Keep the page footer as written.
