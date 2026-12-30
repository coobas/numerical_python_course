# Working on a lesson with a coding agent

Use the [teach-notebook skill](.agents/skills/teach-notebook/SKILL.md) with a coding agent. If discovery is unavailable, ask the agent to read that file directly.

> Open lesson 070 with scripts/lesson.py in a persistent terminal. Read the
> surrounding Czech explanation and run through cell 8. Explain why the error
> occurs, inspect tuple1, and try a clearer example in scratch space. Preserve
> the intentional exception and the student exercises. After editing only the
> relevant source cells, rerun the lesson from a clean kernel and inspect the diff.

## Iterate in one kernel

Run `.venv/bin/python scripts/lesson.py 070` in a persistent terminal.
The project environment already includes Jupyter. For a fresh checkout use
`uv run --python 3.13 python scripts/lesson.py 070`.

```text
:list
:show 7-8
:run 1-8
tuple1
%whos
:run 8
:quit
```

Numbers include Markdown and start at 1. Each colon command rereads the
notebook from disk. Edit the original with a targeted patch, then rerun the
changed cells. Scratch input accepts one line of Python or IPython at a time.
The kernel retains state, even after errors. Restart the command to reset it.
The terminal shows abbreviated text and paths to PNGs, which disappear on exit.

Use JupyterLab for rendered Markdown, widgets, debugger interactions and
student-facing layout. Start it with `.venv/bin/jupyter-lab --no-browser`.
Save browser edits before switching to the terminal. The helper uses a separate
kernel and cannot see unsaved changes or variables from Lab.

## Verify from a clean start

```sh
.venv/bin/python scripts/check_notebooks.py 070 120
.venv/bin/python scripts/check_notebooks.py
```

Three notebooks can run concurrently. Each uses a fresh kernel, a temporary
copy of the lesson directory and a 60-second timeout per cell (five minutes for `%timeit`). Both tools
execute trusted code with your account's permissions. Temporary copies protect
relative file writes only. Neither tool saves outputs into the original notebooks.

For a new deliberate exception set cell metadata such as
`{"expected_error": "ZeroDivisionError"}`. Existing examples are recorded in
`scripts/teaching_errors.json` by filename, position, exact trimmed source and
exception type. Review positions after inserting cells. Lesson 140 also checks
the deliberately failing unittest example. A saved traceback alone never
establishes intent.

A nonzero exit means review is needed. Look at the first error in each lesson
before chasing downstream NameErrors. The report flags skipped cells, changed
or missing exceptions, and unapproved errors, including those matching saved
outputs. Some exercises are incomplete by design. Use `--quick` to skip
timeit benchmarks when iterating. Skips can leave later variables undefined.
A clean run cannot establish numerical correctness or verify visual layout.
