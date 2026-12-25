---
name: catch-up
description: Re-checks an old thread against what is true now, then finishes it, closes it, or says what is left. Use when the user says "catch up", "catch me up", "where are we", "what was this", or "is this still needed" about the thread's work.
---

# Catch up

The user has forgotten this thread. Give them back a **settled** one: either nothing here needs them, or one plain next step does. The thread's own history is stale evidence, so check every claim live before repeating it.

## 1. Check what changed

Read the thread for its goal, then its issues, PRs, branches, worktrees, background jobs, and files. Check each against its live source: fetch `origin`, and read the PR, issue, job, or page as it is now.

Answer all four with evidence:

- Did the work already land, here or in another change?
- Does the original problem still happen on the current default branch, or in the current state of the thing?
- Is another thread, agent, or PR further along on it?
- Has the user since decided something that changes the goal? Check later comments and saved notes.

## 2. Settle it

Pick one. When the evidence for Done or Drop is mixed, pick Continue.

**Done.** The goal is met. Confirm the result where the user would see it, then clean up.

**Drop.** The work is no longer needed. Close the PRs and issues this thread opened, each with a one-line reason and a link to what replaced it. Leave an issue open while its problem is still on the default branch, even when another PR will fix it. Keep a branch that holds unmerged work: push any commits that exist only on this machine, then name the branch in the closing comment. Then clean up. Catching up covers closing this thread's own work, so do it and report it.

**Continue.** The work is still needed. Bring it up to date with its base the way the repository does it, check that the approach still fits what changed, and rerun the checks it touches. Then keep going: do every remaining step you can do yourself, under the repository's normal review and merge rules. If the approach no longer fits, plan the smallest version that does and start on it.

**Clean up** means stopping the processes this thread started, by their recorded IDs once you have checked that each ID still runs the same command, and removing its clean worktrees and scratch. Leave anything with unknown changes and name it.

Leave PRs, issues, and files that other people or threads own as they are. A step that needs the user's approval under their standing rules still needs it here.

## 3. Tell them

Fifteen seconds to read, no commit list, no history of what you tried:

- **What this was**: one sentence on the problem, for someone who has forgotten it.
- **Where it stands**: done, dropped, or still going, with the link that proves it and what changed since they last looked.
- **What you need to do**: "Nothing", or the one thing only they can do. Put your recommendation in it.

When the answer is "Nothing", say so first.
