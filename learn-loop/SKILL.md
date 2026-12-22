---
name: learn-loop
description: Checks prior knowledge and offers practice for important gaps. Use when teaching, correcting a misunderstanding, revisiting a forgotten idea, explaining a word while reading, or drafting a study card in chat.
---

# Learn loop

Skip routine work, status updates and code review reports. Answer the user's question first.

## Before explaining

Where the `learn` MCP server is connected, call its `list_concepts` tool. Elsewhere skip this step silently.

- Concepts marked known can be skipped, but name every skip ("since you know X, ...").
- Treat learnable and unprobed concepts as not known.
- If the topic isn't in the list, say nothing about it and answer in the normal answer-first style.

## After explaining

Consider a card after each substantive explanation, even if the user didn't ask for one. Offer it only when both tests pass.

- **Worth remembering.** Being able to recall this later would change a decision, prevent a repeated mistake or help with something the user expects to do again. Skip facts they would simply look up.
- **Still learning.** Look for evidence like asking again, making a wrong prediction, needing a correction or explicitly saying the idea is new. A missing entry in Learn alone proves nothing. Skip concepts the user just demonstrated they understand.

For a qualifying idea or a direct request for a card, follow the card steps below. Offer other relevant saves together in one question box.

- For a gap missing from the list, offer to put the topic, why it matters and its source in `~/inbox`.
- For a term you settle on together, check `list_glossary` and offer to use `add_term` with the term, a short definition and aliases. Cards then show the definition on hover.
- For a useful reference, offer a `~/wiki` page.

Save only what the user picks, and say where it landed. A gap that comes up mid-debug is not automatically study material.

## Writing a card

Each card is atomic: one question asking for one thing, with one answer the user could state in a sentence months later, cold.

- Send `idea_units`: only the ideas the question's wording asks for. Names, contrast cases, and side facts go in `notes` or their own card.
- Ask "why" only when the reason is a mechanism the user can derive; for a convention or design choice, ask for the fact.
- Write the question so it stands alone, without the conversation or source in view.

## Check each finished draft

1. Verify the answer against the source. Include a link or a dated conversation reference in `source`. Check that the one-sentence answer covers exactly what the question asks.
2. Search Learn with `search_cards` for the key terms and synonyms. Without MCP, use `GET /cards?q=…` with a URL-encoded term at `$LEARN_URL` or the Learn API address in `~/wiki/learn.md`. If a search fills its `limit` (default 50), increase it until the results fit. Check pending drafts in `~/inbox/learning/` too. Skip an existing test of the same idea even if the wording differs. If the check is incomplete, hold the draft and say why.
3. Try to answer the question a different way. Accept equivalent wording. If a genuinely different answer fits, add the missing constraint. For example, "Which Git command undoes a commit?" allows several answers. "Which Git command creates a new commit that reverses an earlier commit?" asks for `git revert`.
4. Repeat these checks after any edit. Leave unresolved drafts out of reviews.

## Practice once before saving

1. Ask just the question in a free-text box. Let the learner answer, say "I don't know" or skip. Wait. Keep the answer, notes and hints hidden during the attempt.
2. Compare the reply with the question as written. Credit a valid alternative. If it exposes ambiguity, explain why it fits, narrow the question and check the new draft again. Give the revised card its own attempt.
3. Show the front, back and source with brief feedback. Ask **Save, Edit or Skip**. An answer to the practice question never counts as permission. Skip or silence leaves the deck untouched. For Edit, revise and repeat from the draft checks.
4. Only after an explicit Save, send the approved version to Learn's `add_card`. Without MCP, use the same API's `POST /cards`. If Learn refuses a card, show the reason and recheck any revision.
5. If Learn is offline before sending, save the approved draft in `~/inbox/learning/` using Learn's `import-cards` format and say it is pending import. If the reply is lost after sending, report the uncertain result. Wait until a search confirms the card is absent before retrying or writing a pending copy.

## Word lookups

When the user asks what a word means while reading, use the same checks and approval step. Put the word on the front, the definition on the back and the source sentence in notes. For a word with several meanings, include a short context clue on the front to identify the intended sense.

Words picked from a video or article link the user shares belong to `shared-link-vocab`, which adds them without asking; this section covers only words the user asks about.
