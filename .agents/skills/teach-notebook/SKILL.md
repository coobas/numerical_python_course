---
name: teach-notebook
description: Develop, explain, debug, or improve teaching examples in this course’s Jupyter notebooks using a persistent IPython kernel. Use for lesson-level work that needs live experiments, including intentional errors and unfinished exercises.
---

# Develop a teaching example

Work from the repository root. Replace 070 with a unique notebook filename prefix. Run Python only through `uv run python`.

**Interactive shell** — Start `uv run python scripts/lesson.py 070` once per lesson. Keep that process open and send newline-separated commands to its standard input. Wait for the `lesson>` prompt before sending more.

**One-shot shell** — Pipe related commands into one process using a quoted here-document. State persists within the batch. For another batch, replay the required setup cells. Use an interactive session when you need to inspect temporary plots before exit.

```sh
uv run python scripts/lesson.py 070 <<'LESSON'
:show 7-8
:run 1-8
tuple1, ("b",) + tuple1[1:]
:quit
LESSON
```

## Iterate in the same kernel

- Locate the example with `:list`. Read the surrounding explanation and exercises with `:show 5-9`. Numbers start at 1 and include Markdown.
- Identify what students should predict or observe. Run prerequisites and the example once with `:run 1-8`. Check the first unexpected error before relying on later results.
- Try single-line Python or IPython probes. For example, after lesson 070’s deliberate tuple assignment error, evaluate `tuple1, ("b",) + tuple1[1:]` to compare the original with a new tuple. Inspect generated PNG paths before closing the session.
- When editing, patch only relevant cell sources in the original notebook. Match the lesson’s language, level and terminology. Prefer a small example with a visible result. Preserve intentional errors and leave student exercises unsolved unless asked otherwise.
- Rerun just the edited range with `:run 8-9`. The helper rereads cells from disk while retaining variables. Recreate mutated inputs before comparing variants. Restart if scratch state or changed prerequisites could affect the result.

## Verify the student experience

Send `:quit`. After edits, run `uv run python scripts/check_notebooks.py 070` in a fresh process. Review the diff for output or metadata churn.

Check deliberate errors by exception type and cause. For new ones use cell metadata such as `{"expected_error":"TypeError"}`. If edits shift or change an existing example, review its position and source in `scripts/teaching_errors.json`. Never approve a failure solely because it was saved.

Report what students will observe and any unverified behavior. The checker flags skips and pre-existing errors too. Use JupyterLab for interactive widgets or layout checks when relevant.
