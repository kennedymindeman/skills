---
name: learn-loop
description: Checks prior knowledge and offers practice for important gaps. Use when teaching, correcting a misunderstanding, revisiting a forgotten idea, explaining a word while reading, saving something the user wants to learn later, or drafting or revising a study card in chat.
---

# Learn loop

Skip routine work, status updates and code review reports. Answer the user's question first.

If the user wants to learn something later, finish the task now, save the example in `~/inbox` and say where.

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

## Link to browser practice

1. Send the checked `prompt`, `answer`, `source`, `idea_units` and optional `notes` to Learn's `draft_card` MCP tool. If the tool is missing, use `POST /drafts` on the Learn API with the same fields.
2. Resolve the returned `path` (`/drafts/<id>/page`) against Learn's browser address in `~/wiki/learn.md`. The API's localhost address may point at a different machine in the browser. Offer the draft with a single Markdown link titled "Practice this card in Learn". Keep the question, answer and hints out of the invitation.
3. Leave the attempt, feedback and **Save, Edit or Skip** to the browser. Only Save there adds the card. Never call `add_card`, post to `/cards` or write an inbox copy for these drafts, even if Learn is offline.
4. Edit retires the draft. When the learner returns to chat for changes, credit any valid alternative and narrow ambiguous wording. Repeat all draft checks and send a fresh practice link.

If a request fails, report the error. For a lost reply or a status request, check `GET /drafts/<id>` when you have the ID. Reuse the link for `question` or `feedback`. Stop for `saved` or `skipped`. For `edit`, wait for the learner's changes. Links expire after 24 hours. A 404 cannot tell you whether the learner saved the card. Check the deck before replacing a missing draft and hold off while the outcome is unclear.

## Word lookups

When the user asks what a word means while reading, use the same checks and approval step. Put the word on the front, the definition on the back and the source sentence in notes. For a word with several meanings, include a short context clue on the front to identify the intended sense.

Words picked from a video or article link the user shares belong to `shared-link-vocab`, which adds them without asking; this section covers only words the user asks about.
