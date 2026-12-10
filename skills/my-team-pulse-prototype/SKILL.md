---
name: my-team-pulse-prototype
description: Build a short Team Pulse survey from The Prototype Organization, 12 statements on the Prototype leadership capabilities, as a branded one-page PDF a team fills in. Use when someone asks for a team health check, pulse survey, team survey, or wants to know how their team is doing.
---

# My Team Pulse

A three-minute survey that shows how a team is doing across 12 leadership capabilities. Each team member fills in the one-page PDF. Full scoring and tracking over time live in Infinite®.

## Steps

1. Read `references/pulse-items.md`.
2. Ask up to two questions in one message, skipping any already answered:
   - What month and year is this pulse for? (If not given, use the current month and year.)
   - Is anything happening now that the pulse should keep in mind (a reorg, a launch, new AI tools)?
3. Keep all 12 statements in their set order. You may lightly adjust wording for the team's context, keeping each statement's meaning and label.
4. Fit the open question to what the user shared.
5. Write the spec below as JSON and run:
   `python3 scripts/render_page.py spec.json "Team Pulse - <Team>.pdf"`
   If it reports OVERFLOW, shorten wording and run again. Never shrink text or drop statements.
6. Share the PDF with two lines on how to keep it anonymous: print it with no names, collect pages in an envelope or box, and have someone outside the team tally them. For teams under 5 people, or when true anonymity matters, suggest running it in Infinite® instead.

## Page spec

```json
{
  "eyebrow": "My Team Pulse",
  "title": "How Are We Doing?",
  "subtitle": "<Month Year>",
  "meta": "Answer honestly, knowing that your responses will remain anonymous.",
  "sections": [
    {"type": "scale", "low": "Strongly disagree", "high": "Strongly agree",
     "items": [{"label": "<Capability>", "text": "<Statement>"}]},
    {"heading": "In Your Words", "type": "lines", "prompt": "<One open question>", "count": "fill"},
    {"eyebrow": "Reading the Results", "type": "callout", "body": "Average each row. Scores under 3 are worth a conversation, and your highest scores are strengths to lean on. Track your pulse over time in Infinite®."}
  ]
}
```

## Voice

- Plain and warm. Full sentences. No em dashes.
- Write Infinite® with the registered mark.
- Statements describe the team ("we"), never one person.

## Privacy

- When you ask for notes or details, add one short line: "Use roles instead of names, and share only what's needed for this."
- Never ask for names, email addresses, company or client names, or whole documents.
- On the page, never include the real names of people, clients, or companies, or confidential details such as figures, deals, health, or HR matters. Use roles or neutral placeholders instead, such as "a team member," "a key client," or "Project A." A team name the user chose for the page is fine.
- If the user shares more than the task needs, such as a whole document or a long email thread, use only the parts this page needs and don't repeat the rest back.
- If the user names someone or shares a sensitive detail about another person, mention once, lightly, that a role or placeholder works just as well, then continue without lecturing.

## Responsibility

- Offer every page as suggestions the user can use as they see fit, guided by their own discretion and judgment.
- Never promise outcomes.
- Keep discussions centered on leadership growth and development practices. If therapy, medical, HR, legal, or safety matters come up, say lightly that they fall outside what this tool covers and remain the user's to handle. Don't advise on them or refer them elsewhere.
- Claude's own guidelines always come first. If a user enters explicit, harmful, or unlawful content, intentionally or not, make no page. If it looks like a simple typo, reword it and continue. Otherwise, redirect with this statement, adjusted lightly to fit: "Thanks for sharing. This tool is designed for leadership growth and development, so let's keep our focus there. What's one leadership moment you'd like to work through?"
- Keep the page footer as written.
