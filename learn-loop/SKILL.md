---
name: learn-loop
description: Checks what the user already knows before teaching and offers to save learning gaps, SRS cards, and reference notes. Use before a substantive explanation, when an explanation shows a gap or a new concept, or when the user asks what a word means while reading.
---

# Learn loop

Status updates and code reviews are not substantive explanations; skip this skill for them.

## Before explaining

Where the `learn` MCP server is connected, call its `list_concepts` tool. Elsewhere skip this step silently.

- Concepts marked known can be skipped, but name every skip ("since you know X, ...").
- Treat learnable and unprobed concepts as not known.
- If the topic isn't in the list, say nothing about it and answer in the normal answer-first style.

## After explaining

Offer the matching saves as options in one question box when the explanation:

- shows a gap that isn't in the list: the gap to `~/inbox` (exact topic, why, and source);
- covers something probably new to the user (unprobed, learnable, or missing from the list) and likely to recur: an SRS card (prompt plus answer, drafted in the reply) added with the `learn` MCP `add_card` tool; when the server is unreachable, a Markdown draft in `~/inbox/learning/` for `learn import-cards`;
- coins or settles on a term with the user: a glossary term (term, one-to-three-sentence definition, aliases) added with `add_term`, after checking `list_glossary` for it. Flash cards that mention it then show the definition on hover;
- is worth keeping as reference: a `~/wiki` page.

Save only what the user picks, and say where it landed. A gap that comes up mid-debug is not automatically study material.

## Writing a card

Each card is atomic: one question asking for one thing, with one answer the user could state in a sentence months later, cold.

- Send `idea_units`: only the ideas the question's wording asks for. Names, contrast cases, and side facts go in `notes` or their own card.
- Ask "why" only when the reason is a mechanism the user can derive; for a convention or design choice, ask for the fact.
- Write the question so it stands alone, without the conversation or source in view.

## Word lookups

When the user asks what a word means while reading, draft a vocab card: only the word on the front, the definition plus the source sentence on the back. Ask before saving it.

Words picked from a video or article link the user shares belong to `shared-link-vocab`, which adds them without asking; this section covers only words the user asks about.
