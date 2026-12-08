---
name: shared-link-vocab
description: Adds words the user likely doesn't know from a video, article, or Reddit thread they share to their Learn deck as review cards. Use whenever the user pastes or shares a link to a video (YouTube or any other), an article (blog post, essay, news story, paper), or a Reddit thread or post, whatever they share it for.
---

# Shared-link vocab

Every video or article link the user shares is also vocabulary they meet. This skill turns the words they likely don't know into Learn cards on the side, then gets back to whatever they shared the link for. It owns vocab from shared links; `learn-loop` keeps the words the user asks about.

Cards go straight into reviews with no approval step. The user chose that on purpose, as an exception to the "post only approved cards" rule in Learn's README and `learn-loop`; Learn's own card checks are the only gate.

`$LEARN_DB` and `$LEARN_URL`, when set, point this skill at a test deck. Keep the `${...:-default}` forms in the commands below as written, so the real deck stays untouched while they are set.

## 1. Read the piece

- YouTube or Reddit: `fetch-media` owns the recipe. Use the transcript, not the watch page.
- Anything else: the normal fetch (`WebFetch`, or `curl` when that returns nav chrome).

Note the piece's title. When the piece can't be read, skip this skill without comment and carry on with the user's request.

## 2. Pick the words

A **candidate** is a word or term the user likely doesn't know: technical jargon outside everyday software engineering and uncommon general words alike (_anneal_, _ultra vires_, _sinecure_). The user is an experienced software engineer and a fluent English reader, so common programming terms and everyday words are never candidates.

Drop each candidate already in the deck or known; skip this check when the database file is missing.

```sh
sqlite3 -readonly "${LEARN_DB:-$HOME/.local/share/learn/learn.db}" \
  "SELECT 'card', prompt FROM cards WHERE prompt LIKE '%<stem>%' OR answer LIKE '%<stem>%'
   UNION ALL SELECT 'concept', name FROM concepts WHERE state = 'known' AND name LIKE '%<stem>%'"
```

`<stem>` is the word's root, so _idempotent_ also finds _idempotency_. A candidate is a duplicate when a returned card asks for its meaning or has it as the answer, or a known concept names it. Join several stems with `OR` to check them in one query.

Keep at most **5** per piece, the ones most worth knowing, so one long video can't flood the reviews. Zero is a fine result.

## 3. Post each card

The front is the word alone, as Learn's own vocab cards are. The back is its meaning as the piece uses it, in one sentence. `<learn-api>` is the Learn API address in `~/wiki/learn.md`:

```sh
curl -s --max-time 60 -w '\n%{http_code}\n' -X POST "${LEARN_URL:-<learn-api>}/cards" -H 'Content-Type: application/json' -d @card.json
```

```json
{
  "prompt": "sinecure",
  "answer": "A paid position that requires little or no work.",
  "idea_units": ["paid position with little or no work"],
  "source": "<piece title> - <URL>",
  "notes": "\"<the sentence from the piece that uses the word>\""
}
```

- `notes` quotes the piece's sentence verbatim; for a video, add its timestamp link (`https://youtu.be/<ID>?t=<SECONDS>`).
- `201` means the card is in reviews. A `400` is Learn refusing the card, and any other error fails only that card: drop the word and go on.
- When the API is unreachable (connection refused, timeout), write one Markdown draft per card to `~/inbox/learning/` in the shape Learn's README gives for `learn import-cards`: a `Source:` line, the `**Q:**`/`**A:**` pair, and the sentence under `## Steps used to teach it`, which import turns into the notes.

## 4. Tell the user in one line, then carry on

One line with the count and the words, then straight into what the user shared the link for:

> Added 3 words to Learn: sinecure, ultra vires, anneal.

For the fallback say "Saved 3 words to `~/inbox/learning/` (Learn unreachable): ...", and when nothing passed say "No new words for Learn." That line is all the room the vocab work takes in the reply.
