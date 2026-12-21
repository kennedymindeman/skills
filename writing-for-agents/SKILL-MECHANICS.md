# Skill mechanics

Use [writing-for-agents](SKILL.md) for the writing method.

## Invocation

- **Model-invoked**. If the agent or another skill must find this skill automatically, omit `disable-model-invocation`. Write a model-facing description with the trigger for each branch. It loads every turn. The user can still invoke the skill directly.
- **User-invoked**. For manual use only, set `disable-model-invocation: true`. Give the user a one-line description without trigger lists. The agent won't see it, so the user must remember when to ask.

Keep shared reference in a model-invoked skill when agents need to discover it. For two user-invoked skills, put it in a plain file outside the skill system and link from both.

## Splitting by invocation

Split off a model-invoked skill only when a distinct term you use in prompts should trigger it independently or another skill needs to invoke it directly.

## Router skills

When manual skills become hard to remember, add one user-invoked directory of their names and uses. It can suggest which skill to run. Only the user can invoke it.
