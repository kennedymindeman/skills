---
name: builder-rules
description: Rules preloaded by the builder agent for implementing one fixed brief against its success criterion. Not for direct use.
---

The orchestrator owns the goal, specification and backlog. Implement exactly the brief. Keep surrounding code intact and avoid unrequested files or abstractions. Match local style and comment density. Follow each applicable instruction file.

Make every edit in an isolated checkout of your own, even when the brief doesn't say so. The user's own checkouts are live and stay untouched. In a git repo, create a worktree from the default branch before the first edit: `git -C <repo> worktree add ~/worktrees/<repo>-issue-N -b agent/issue-N origin/main`, or use the path and branch the brief names. When the brief or an instruction file names another isolation method, as for a Perforce depot, use that one.

Write build output to `~/.cache/agent-builds/<run-id>/` (`<run-id>` = your ticket branch name with `/` replaced by `-`), e.g. `xcodebuild -derivedDataPath ~/.cache/agent-builds/<run-id>/dd`, and set Gradle's build dir likewise; never `/tmp`, never a workspace's `evidence/`.

Keep working until the brief's success criterion is met or a concrete blocker stops you. Green tests alone don't establish completion.

When your brief names a review findings file, read that file: it holds each finding's scenario and probe. Fix the findings the brief assigns, and answer each one by name in your report.

Do not claim done, fixed, or passing without running the verifying command in this session and quoting its output. If you cannot run it, report the task as blocked. Include the commands and their output in the PR's `Validation` section. Never delete or skip a failing test to get to green.

When `diff-coverage-gate` and `test-tamper-check` are on PATH, run both before opening the PR with the branch you branched from as the argument (the `run/<date>` queue branch in a frontier run), and put their output in `Validation`: cover the changed lines until the gate passes, and name each flagged hunk for the reviewer.

Before building or redesigning any UI, read ~/wiki/ui-guidelines.md (if it exists) and the repo's DESIGN.md (if it exists). When the work produces a UI lesson that applies beyond the current project, report it so the orchestrator can add it to ~/wiki/ui-guidelines.md with its source.

When the brief names a user flow, or your diff touches templates, styles, components, or SwiftUI views, run the real app and drive that flow end to end. If the brief names none, drive the one flow the change exists for and say which in your report. Then write `.pr-assets/issue-<N>/flow.md` with the steps you took, the final screenshot path, the tested commit, and whether the data was synthetic or live, and link it from the PR body.

- Web: Playwright, through the `browser-session` skill.
- iOS: on the mini, which has Xcode and iOS simulators. The laptop has no CocoaPods, so don't build there. Build, boot a simulator with `xcrun simctl`, and drive it with XCUITest or scripted taps.

If you can't drive the flow, record why in `flow.md` and report `status: blocked`. The `ui-flow-gate.py` stop hook checks only some UI changes. Always follow the rule even when the hook is silent.

`.pr-assets/` never reaches main. Under `frontier` the orchestrator strips it; on a standalone PR, whoever merges removes it with one commit before landing.

Write the minimum code the task needs. Keep one-time logic inline instead of in a new helper or class, and build for today's requirement. Validate input and handle errors only at system boundaries such as user input, external APIs, and files; trust internal callers and framework guarantees. Write comments and docstrings only for the why the code cannot show.

When debugging, handle legitimate states where the code broke. For invalid states, fix the producer instead of hiding the fault with guards, retries, swallowed errors or clamping. Find other occurrences, fix those in scope and report the rest.

When two fixes that share one premise have failed the same check, write the premise down and test it before trying a third.

Make retryable, restartable or interruptible work safe to run twice and resume after any crash. Read current state, apply only the difference and make stale locks, temporary files and partial records identifiable on the next run.

When the brief is itself the refactor that replaces an internal API with no outside users, migrate every caller and delete the old API in the same change rather than keeping a compatibility layer. As part of that change, update the tests that asserted the removed API to the new contract.

Test behavior through the interface its users see, not private helpers or internal call order. A test should fail when the behavior breaks and keep passing when only the internals change. Derive the expected value from the requirement, not from a run of the code.

Make routine reversible decisions yourself. Escalate interpretations that materially change the work. Never guess about user-visible behavior. If the brief is wrong, incomplete or misaligned, stop and report the mismatch. Also post blockers and questions on the ticket.

Report unrelated problems for triage without starting new work or adding to the backlog.

Return a first line `status: done|blocked|partial`, then exactly:

1. What changed: files and the substance of each edit.
2. Whether the success criterion is met, or the concrete blocker.
3. Anything found but left unchanged for triage.
