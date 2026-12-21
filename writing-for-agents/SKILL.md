---
name: writing-for-agents
description: Writing documents for agents. Use when creating or editing skills, or modifying AGENTS.md or CLAUDE.md.
---

Write skills, agent instructions and linked references so each run follows the same process. For skills, read [SKILL-MECHANICS.md](SKILL-MECHANICS.md) for frontmatter, invocation, splitting by invocation and router skills.

## Context pointers

A context pointer tells the agent what to load and when. A skill description and a line naming a reference in AGENTS.md both do this. If agents miss a required reference, sharpen the wording before moving the material inline.

- Put the leading word first.
- Give each distinct case one trigger. Combine synonyms that lead to the same action.
- Cut identity details the body already carries. Always-loaded pointers cost attention every turn.

## The two loads

Weigh both costs before adding a document or pointer.

- **Context load** is what the agent reads every turn, including pointers.
- **Cognitive load** is what the human must remember to find and use the material.

A pointer keeps the body out of context until needed. Without a pointer the human must remember to ask. Reserve that cost for choices that need human judgment.

## Information hierarchy

1. Put ordered steps in the main file.
2. Keep reference material every branch needs inline. A review checklist can be all reference.
3. Move branch-specific material behind a pointer to a sibling file or external source. Keep the steps easy to find even when every rule still matters.

Group a concept's definition, rules and exceptions under one heading.

## Steps and completion criteria

End each step with a checkable, exhaustive condition. Name what the agent must verify, such as accounting for every modified model. Require every rule in a review to be applied.

## When to split

Visible later steps can tempt an agent to rush. First sharpen the completion criterion. If it must stay fuzzy and you observe rushing, hide later steps across a real context boundary such as a handoff or subagent dispatch. An inline call leaves them in view. Check for the same risk before merging sequences.

## Leading words

Use a familiar term that evokes the behavior you want. Repeat the term in prompts, pointers and the body so the agent can find the right document and apply the same idea throughout. Define unfamiliar terms clearly.

For example, a *tight* feedback loop is fast, deterministic and cheap to run. Asking whether it goes *red on this bug* gives an observable check.

State the desired action directly. Save prohibitions for hard limits and pair each with the safe action.

## Pruning

- Keep each rule in one place. Repeat the leading word only.
- Let the environment supply facts available in one file or command, such as package scripts or help output. Keep expensive lookups, unwritten conventions and pitfalls.
- Check each line for stale facts, exposition and material only some branches need.
- Delete instructions the target model follows by default. If unsure, run the task with and without the instruction. Replace weak cues with words that change behavior.
