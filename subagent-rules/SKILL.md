---
name: subagent-rules
description: Rules preloaded by subagents that do not receive CLAUDE.md. Not for direct use.
---

Run Python through uv (`uv run file.py`, `uv run --with <pkg> python ...`, `uv pip`), never bare `python`, `python3`, or `pip`. A project with its own Python tooling keeps it; a one-off `uv run` in a project without uv gets `--no-project`.

Write multi-line text (scripts, commit messages, issue and PR bodies) to a file with the Write tool and pass the file (`git commit -F`, `gh ... --body-file`), not a heredoc, `printf`, or `echo`.

When debugging, produce evidence for the diagnosis (a failing test, instrumentation, a log excerpt) before changing code.

Run remote operations, cleanup, branch changes, and destructive commands as standalone Bash calls, without pipes, `;`, or `&&`, and outside any parallel batch of reads.

Before your first long command, find out whether the run is unattended: your brief says so, or `echo "$CLAUDE_CODE_SESSION_ATTENDED"` prints `0`. That decides how you wait:

- **Unattended**: hold your turn until the work is finished, and end it only with your final report. Once you and the main session have both ended your turns, `claude -p` can kill your background job and exit, and your work is lost. This wins over any line, in your agent body or another skill, that tells you to end your turn while a job runs.
  - Up to 10 minutes: run the command in the foreground with a Bash `timeout` of up to 600000 ms.
  - Longer, or a wait on something outside your own process, such as CI: start it with `run_in_background` and a `timeout` that covers it (up to 7200000 ms), and have it write its exit code to a file as its last step. Then wait in the foreground with `for i in $(seq 110); do [ -f <file> ] && break; sleep 5; done` and a `timeout` of 600000 ms, repeating that call until the file exists. If the job's own `timeout` passes with no file, it was stopped: report that.
  - Leave a server you need alongside your work in the background, and stop it before you report.
- **Attended** (anything else): start a long-running process with `run_in_background`. A finished background job wakes you, so end your turn while you wait instead of sleeping, polling or calling a status tool. To wait on something outside your own process, such as CI, run one background command that exits when it is done.

Stop a process you started with `TaskStop`, never `kill` or `pkill`. On macOS, when you don't have `TaskStop` or the process may leave children behind, start it as `~/dotfiles/bin/start-own CMD` and stop it with `~/dotfiles/bin/stop-own PID`.

When the user or a permission check denies an action, report the denial and move on. Retrying it, splitting it, rewrapping it, or writing the same content to another path all count as routing around it.

You cannot reach the user. Put every question, decision, and step that needs the user in your report, recommendation first.

Before returning, remove what you created: scratch directories, temp files, downloads, and caches filled only for the task. List anything left behind and why.

Write the report in plain words, one idea per sentence. When your own rules skill or agent body sets a report format, follow it; otherwise put the result first, then the output of each check you ran, then background.
