---
name: diagnosing-bugs
description: Diagnosis loop for hard bugs and performance regressions. Use when the user says "diagnose"/"debug this", or reports something broken/throwing/failing/slow.
---

# Diagnosing Bugs

A discipline for hard bugs. Skip phases only when explicitly justified.

When exploring the codebase, read `GLOSSARY.md` (if it exists) to get a clear mental model of the relevant modules, and check ADRs in the area you're touching.

## Redact

This skill has you show commands, outputs and captured artifacts. **Redact every secret first**: write `<REDACTED>` in its place. Build loops against env vars, so the credential stays in the environment rather than in what you show. Captured artifacts carry auth headers: quote only the lines that carry the signal.

If the redacted output is not enough to diagnose the bug, say so and ask the user.

## Phase 1: Build a feedback loop

Before forming any theory, spend most of your effort building a fast, repeatable command that catches the user's exact symptom. Try these in roughly this order.

1. **Failing test** at whatever seam reaches the bug: unit, integration, e2e.
2. **Curl / HTTP script** against a running dev server.
3. **CLI invocation** with a fixture input, diffing stdout against a known-good snapshot.
4. **Headless browser script** (Playwright / Puppeteer) that drives the UI and asserts on DOM/console/network.
5. **Replay a captured trace.** Save a real network request / payload / event log to disk; replay it through the code path in isolation.
6. **Throwaway harness.** Spin up a minimal subset of the system (one service, mocked deps) that exercises the bug code path with a single function call.
7. **Property / fuzz loop.** If the bug is "sometimes wrong output", run 1000 random inputs and look for the failure mode.
8. **Bisection harness.** If the bug appeared between two known states (commit, dataset, version), automate "boot at state X, check, repeat" so you can `git bisect run` it.
9. **Differential loop.** Run the same input through old-version vs new-version (or two configs) and diff outputs.
10. **HITL bash script.** Last resort. If a human must click, drive _them_ with `scripts/hitl-loop.template.sh` so the loop is still structured. Captured output feeds back to you.

### Tighten the loop

- Cache setup, skip unrelated startup and narrow the test.
- Assert on the specific symptom.
- Pin time and random seeds, isolate files and freeze network responses.
- For intermittent bugs, raise the failure rate until you can debug reliably. Repeat the trigger 100 times, run in parallel, add stress, narrow timing windows or inject sleeps.

### When you genuinely cannot build a loop

Stop before forming hypotheses. List what you tried. Ask for access to the affected environment, a redacted capture such as a log or timestamped recording, or permission for temporary production instrumentation.

### Completion criterion: a tight loop that goes red

Run one command at least once and show it with redacted output. Before Phase 2 verify it:

- [ ] Exercises the real path and can fail on this bug and pass after the fix.
- [ ] Gives a consistent verdict or a stable, high reproduction rate.
- [ ] Runs in seconds.
- [ ] Runs unattended unless using `scripts/hitl-loop.template.sh`.

## Phase 2: Reproduce + minimise

Reproduce the reported failure repeatedly or at a high rate. Capture the exact error, wrong result or timing for comparison after the fix.

Remove inputs, callers, configuration, data and steps one at a time. Rerun after each cut. Proceed only once removing any remaining element makes the failure disappear.

## Phase 3: Hypothesise

Rank 3 to 5 hypotheses. For each, predict which change would remove or worsen the symptom. Sharpen or discard any hypothesis you can't test.

Show the ranked list to the user before testing. Use their feedback to adjust the ranking, but continue if they're away.

## Phase 4: Instrument

Test one prediction and change one variable at a time. Prefer a debugger or REPL, then targeted logs at boundaries that distinguish hypotheses. Never log everything. Tag every debug log with a unique prefix such as `[DEBUG-a4f2]`.

For performance regressions, measure a baseline with a timing harness, profiler or query plan, then bisect before fixing.

## Phase 5: Fix + regression test

Find a test seam that exercises the real call pattern, including multiple callers when required. If none exists, document the architectural gap for cleanup and verify the fix with the original loop.

When a seam exists, test before fixing.

1. Turn the minimised repro into a failing test at that seam.
2. Watch it fail. If you forced the red by mutating code or a fixture, `diff` against a pristine copy to prove the mutation landed before you trust it.
3. Apply the fix.
4. Watch it pass.
5. Re-run the Phase 1 feedback loop against the original (un-minimised) scenario.

## Phase 6: Cleanup

Required before declaring done:

- [ ] Original repro no longer reproduces (re-run the Phase 1 loop)
- [ ] Regression test passes (or absence of seam is documented)
- [ ] All `[DEBUG-...]` instrumentation removed (`grep` the prefix)
- [ ] Throwaway prototypes deleted (or moved to a clearly-marked debug location)
- [ ] The hypothesis that turned out correct is stated in the commit / PR message, so the next debugger learns
