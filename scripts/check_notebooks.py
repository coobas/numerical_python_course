"""Run trusted course notebooks in fresh kernels. Cell numbers are one-based."""
import argparse
from contextlib import contextmanager
import json
import os
import re
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import nbformat
from nbclient import NotebookClient

NOTES = Path(__file__).resolve().parents[1] / "lecture_notes.cz"


TEACHING = json.loads(Path(__file__).with_name("teaching_errors.json").read_text())


def skip_reason(source):
    if source.strip() == "fact_b(4)":
        return "pdb breakpoint"
    if re.search(r"(?m)^\s*(%debug|%pdb|%install_ext|!mpirun|[!%]pip )", source):
        return "interactive or external command"
    if re.search(r"\binput\(|pd.read_html\([\"']https", source):
        return "stdin or network"
    if "pyopencl" in source:
        return "GPU device selection"


@contextmanager
def session(notebook):
    with tempfile.TemporaryDirectory() as tmp:
        cwd = shutil.copytree(NOTES, Path(tmp) / NOTES.name)
        client = NotebookClient(notebook, kernel_name="python3", allow_errors=True,
                                timeout_func=lambda cell: 300 if "%timeit" in cell.source else 60,
                                record_timing=False)
        manager = client.create_kernel_manager()
        manager.kernel_spec.argv[0] = sys.executable
        if os.name == "posix":
            manager.transport = "ipc"
            manager.ip = str(Path(tmp) / "kernel")
        with client.setup_kernel(cwd=str(cwd)):
            yield client, cwd


def check(path, quick=False):
    notebook = nbformat.read(path, as_version=4)
    issues = []
    examples = TEACHING.get(path.name, {}).copy()
    executed = 0
    expected = 0
    skipped = 0
    try:
        with session(notebook) as (client, _):
            for number, cell in enumerate(notebook.cells, 1):
                if cell.cell_type != "code" or not cell.source.strip():
                    continue
                reason = skip_reason(cell.source)
                if quick and ("%timeit" in cell.source or "paiwise_times_all" in cell.source):
                    reason = "benchmark"
                tags = cell.metadata.get("tags", [])
                if reason or "skip-execution" in tags:
                    skipped += 1
                    issues.append(f"  {number} SKIP {reason or 'tag'}")
                    continue
                saved = [o.ename for o in cell.outputs if o.output_type == "error"]
                # IPython shell commands otherwise only print failures.
                original = cell.source.strip()
                if original.startswith("!"):
                    cell.source += "\nif _exit_code: raise RuntimeError(f'shell exit {_exit_code}')"
                client.execute_cell(cell, number - 1)
                executed += 1
                errors = [o for o in cell.outputs if o.output_type == "error"]
                actual = [o.ename for o in errors]
                # The first unittest demonstration is intentionally broken.
                if (path.name.startswith("140_") and number == 10
                        and original == "!python auto_test.py"):
                    output = "".join(o.text for o in cell.outputs if o.output_type == "stream")
                    if (actual == ["RuntimeError"] and errors[0].evalue == "shell exit 1"
                            and "FAILED (failures=4)" in output):
                        expected += 1
                        continue
                    issues.append(f"  {number} expected four failing tests")
                wanted = cell.metadata.get("expected_error")
                example = examples.pop(str(number), None)
                if example:
                    source, wanted = example
                    if source != original:
                        issues.append(f"  {number} teaching example changed")
                        wanted = None
                if wanted:
                    if actual == [wanted]:
                        expected += 1
                        continue
                    label = f"expected {wanted}"
                elif actual:
                    label = "saved" if actual == saved else "review"
                elif saved or "raises-exception" in tags:
                    label = "no longer raises"
                else:
                    continue
                detail = " ".join(f"{o.ename}: {o.evalue}" for o in errors)
                issues.append(f"  {number} {label} {detail.splitlines()[0][:130] if detail else saved}")
    except Exception as exc:
        issues.append(f"  STOP {type(exc).__name__} {str(exc)[:120]}")
    if examples:
        issues.append(f"  Unchecked teaching examples: {list(examples)}")
    print(f"{path.name} ran={executed} expected={expected} skipped={skipped}", *issues,
          sep="\n", flush=True)
    return bool(issues)


if __name__ == "__main__":
    os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="skip timed benchmarks")
    parser.add_argument("prefixes", nargs="*", help="notebook filename prefixes")
    args = parser.parse_args()
    paths = sorted(NOTES.glob("*.ipynb"))
    if args.prefixes:
        paths = [p for p in paths if p.name.startswith(tuple(args.prefixes))]
    if not paths:
        sys.exit("No matching notebooks")
    print(sys.executable, sys.version, flush=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(lambda path: check(path, args.quick), paths))
    print(f"{len(paths)} notebooks, {sum(results)} need review")
    sys.exit(int(any(results)))
