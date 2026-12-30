"""Explore a lesson in a persistent, disposable Jupyter kernel."""
import base64
import os
import sys
from pathlib import Path

import nbformat

from check_notebooks import NOTES, session, skip_reason


def display(cell, cwd, number):
    for i, out in enumerate(cell.outputs):
        if out.output_type == "error":
            print(out.ename, out.evalue)
        elif out.output_type == "stream":
            print(out.text[:2000], end="")
        else:
            print(out.data.get("text/plain", list(out.data))[:2000])
            if "image/png" in out.data:
                file = cwd / f"cell-{number}-{i}.png"
                file.write_bytes(base64.b64decode(out.data["image/png"]))
                print(file)


def explore(path):
    book = nbformat.read(path, 4)
    with session(book) as (client, cwd):
        print(path.name, cwd)
        print(":list | :show 8 | :run 1-8 | :run 8 | :quit | Python or IPython input")
        while True:
            try:
                line = input("lesson> ").strip()
            except EOFError:
                return
            if line == ":quit":
                return
            if not line:
                continue
            if not line.startswith(":"):
                cell = nbformat.v4.new_code_cell(line)
                book.cells.append(cell)
                try:
                    client.execute_cell(cell, len(book.cells) - 1)
                    display(cell, cwd, "scratch")
                finally:
                    book.cells.pop()
                continue
            book.cells = nbformat.read(path, 4).cells
            if line == ":list":
                for n, cell in enumerate(book.cells, 1):
                    print(n, cell.cell_type, cell.source.strip().split("\n")[0][:90])
                continue
            command, _, span = line.partition(" ")
            start, _, stop = span.partition("-")
            if (command not in (":show", ":run") or not start.isdecimal()
                    or not (stop or start).isdecimal()
                    or not 1 <= int(start) <= int(stop or start) <= len(book.cells)):
                print("Use :show N or :run N-M with one-based cell numbers")
                continue
            for n in range(int(start), int(stop or start) + 1):
                cell = book.cells[n - 1]
                if command == ":show":
                    print(n, cell.source)
                elif cell.cell_type == "code" and cell.source.strip():
                    if skip_reason(cell.source) or "skip-execution" in cell.metadata.get("tags", []):
                        print(n, "skipped")
                        continue
                    print(f"[{n}]")
                    client.execute_cell(cell, n - 1)
                    display(cell, cwd, n)


if __name__ == "__main__":
    os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"]
    matches = [p for p in NOTES.glob("*.ipynb") if len(sys.argv) == 2 and p.name.startswith(sys.argv[1])]
    if len(matches) != 1:
        sys.exit("Provide one unique lesson prefix, e.g. lesson.py 070")
    explore(matches[0])
