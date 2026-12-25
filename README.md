# skills

Agent skills for Claude Code and GitHub Copilot: owned behavior and modified forks of third-party skills. Install third-party skills from their upstream repository instead of vendoring them here; fork one into this repo only when it needs local modifications, or when its plugin is off because the plugin duplicates skills here.

Some skills assume a personal setup (`~/inbox`, `~/wiki`, a laptop/mini ssh pair). The background-agent policies below work anywhere.

## Installation

Install the background-agent policies that the agents in [dotfiles-shared](https://github.com/kennedymindeman/dotfiles-shared) preload, plus `review-evidence`, which its shared rules point to:

```sh
npx skills add kennedymindeman/skills -g -a claude-code -s subagent-rules researcher-rules builder-rules review-evidence -y
npx skills add kennedymindeman/skills -g -a github-copilot -s subagent-rules researcher-rules builder-rules review-evidence -y
npx skills add kennedymindeman/skills -g -a codex -s review-evidence -y
```

Eleven skills are copied from Matt Pocock's skills (listed in `THIRD_PARTY_NOTICES.md`); see each one's `LICENSE`. The Copilot `researcher` agent in dotfiles-shared preloads `research`:

```sh
npx skills add kennedymindeman/skills -g -a github-copilot -s research -y
```

## Skills

- **subagent-rules** — the shared rules for subagents that start without
  CLAUDE.md: uv for Python, multi-line text passed as a file, evidence before a
  fix, scratch cleanup, denials, and asks in the report.
- **researcher-rules** — keep background research and review read-only,
  neutral, source-grounded, and explicit about uncertainty.
- **builder-rules** — implement one fixed brief against its explicit
  success criterion without widening scope or growing the backlog.
- **dump** — capture a thought verbatim to `~/inbox/` without asking anything or
  leaving the current task; **triage** empties the inbox later.
- **triage** — empty `~/inbox/`: cluster the dumps, route each one to the
  learning queue, a GitHub issue, the wiki, do-now, someday, or drop, with the
  user approving every destination, then archive and commit the pass.
- **frontier** — run a repo's issue frontier via subagents: audit the board,
  dispatch one caged builder per ticket, review, merge, and keep the tracker
  honest.
- **fetch-media**: read YouTube transcripts and frames, whole Reddit threads, and forums with public APIs.
- **distill-video** — turn a YouTube link into a thesis plus timestamped evidence and a transcript-backed Q&A, instead of watching the whole thing.
- **import-schedule** — turn a schedule screenshot into Google Calendar events, writing nothing until the parsed list is confirmed.
- **read-document** — extract text from PDF/docx/pptx/xlsx before reading; visual reads only for scans/layout.
- **catch-up** — re-check an old thread against what is true now, then finish it, close it, or say the one thing left.
- **watch** — arm a background watch (Bash until-loop or Monitor) instead of polling for an external condition.
- **unslop** catches AI writing patterns. For consistent use, add "Apply `unslop` to every reply and every file you write. Read it once per session and reuse the checks while they're in context." to your standing instructions. Use `/unslop` to edit a draft.
- **browser-session** — Playwright automation under per-site storageState bot logins.
- **possessions** — review problems with owned expensive things via their wiki pages and open questions.
- **fetch-amazon** — read Amazon product pages and search results (browser-UA fetch + parser); canonical `/dp/ASIN` links, buybox price, specs.
- **education-ui** — design/restyle UI for learning or reading-heavy tools: calm, legible, professional, non-persuasive; every rule tied to a cited finding (review and vetting in [learn/docs/research](https://github.com/kennedymindeman/learn/tree/main/docs/research)).
- **best-of-n** — fan several isolated builders out on one hard task, each on a
  different plan, and keep the one winner that passes the check and a blind
  reviewer's execution-grounded pick.
- **mobile-gestures** — gesture and touch rules for iOS, Android, and mobile web: every gesture gets a visible tap path and an accessibility action, each rule cited; overrides other design skills on gestures.
- **blind-redesign** — fresh designs for a screen from builders who never see the current UI, compared with the current design under shuffled neutral names.
- **video** — make a short narrated video (explainer, motion graphics, math animation) from a topic or script.
- **review-evidence** — what evidence a review needs per kind of change: flows, same-viewport screenshots, test output, hook replays, simulator control states, list-motion videos.
- **app-release** — one semver version per app, derived store build numbers, and who gets which TestFlight or Firebase build when.
- **learn-loop** — check the learn database before teaching, then offer gap, SRS card, or wiki saves.
- **shared-link-vocab** — add up to five words the user likely doesn't know from any shared video or article to the learn deck, skipping ones already there.
- **hotels** — link each hotel to its own booking page and a Google Maps search.
- **memes** — send a meme from `~/wiki/memes.md` when a moment fits, and save pasted ones there.
- **weight-space-programming** — write or edit neural network weights directly from known rules, with no gradient training.
- **blast-radius** — find what a change breaks outside its diff, and prove the one fact it is safe because of by running real code.
- **benchmark-checklist** — vet a measured performance or eval number (limiter, tuning, errors, repeatability, relevance) before reporting or acting on it.
- **sharpen** — user-invoked (`/sharpen`) rewrite of a prompt into a deeper version of the task, not a bigger one.
- **decision-log** — user-invoked (`/decision-log`, or named in a brief) trail of one TSV row per decision (what, why, evidence, result) for unattended or multi-phase runs, audited against the transcript before handback.
- **grilling**, **domain-modeling**, **wayfinder** — copies of Matt Pocock's
  planning skills (mattpocock/skills 1.3.1): interview the user one round of
  questions at a time (loading domain-modeling in a repo), sharpen a project's glossary and ADRs, and chart an
  effort too big for one session as a map of decision tickets (user-invoked).
- **writing-for-agents** — copy of Matt Pocock's guide to writing skills,
  AGENTS.md, and other documents agents read; this repo's AGENTS.md loads it.
- **swiftui-expert-skill**, **ios-hig-design**, **impeccable** — third-party
  SwiftUI, iOS HIG, and frontend design skills, copied only to shorten their
  descriptions, which sit in every session's context.
- **diagnosing-bugs**, **tdd**, **prototype**, **research**, **codebase-design**,
  **improve-codebase-architecture**, **retro** — copies of Matt Pocock's
  engineering skills (mattpocock/skills 1.3.1), kept here so the plugin can stay
  off: a bug diagnosis loop, red-green TDD, throwaway prototypes, sourced
  research notes, deep-module design vocabulary, a user-invoked architecture
  report, and a user-invoked session retrospective.

## Retired

- **teach** — fork of Matt Pocock's `/teach`. Post-ship,
  the teach/SRS boundary was reversed and the two converged into one learning
  app ([learn#114](https://github.com/kennedymindeman/learn/issues/114)). The
  skill directory, its symlink, and its spec are gone
  ([learn#117](https://github.com/kennedymindeman/learn/issues/117)); the
  renderer lives on in the
  [learn](https://github.com/kennedymindeman/learn) repo.
- **technical-writing** — docs style guide imported from Cursor's pstack
  plugin. Never invoked; the Direct output style and the global plain-language and PR-writing
  rules already cover its sentence rules.
- **paste-screenshot** — fetched a pasted screenshot through the clipaste
  tunnel. The shotpaste daemon now copies each screenshot to the session's
  machine before the path is pastable, so the file is already local and
  Claude Code attaches it.
