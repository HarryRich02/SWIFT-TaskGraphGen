"""Controller: load YAML, validate, render C templates and the expected DOT."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

import model

HERE = Path(__file__).parent


def make_env() -> Environment:
    return Environment(
        loader=FileSystemLoader(HERE / "templates"),
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
        undefined=StrictUndefined,
    )


def clang_format(paths) -> None:
    """Templates own structure; clang-format owns line-wrapping, which depends
    on identifier lengths and so cannot be decided statically in a template."""
    # Prefer the pinned copy installed beside this interpreter (venv), even
    # when the venv is not activated.
    exe = shutil.which("clang-format", path=str(Path(sys.executable).parent)) or shutil.which(
        "clang-format"
    )
    if exe is None:
        print("warning: clang-format not found; output left unformatted", file=sys.stderr)
        return
    subprocess.run([exe, "-i", "--style=file", *map(str, paths)], check=True, cwd=HERE)


def dot(graph: model.TaskGraph) -> str:
    lines = [f"digraph {graph.name} {{"]
    lines += [f"  {a} -> {b};" for a, b in graph.edges()]
    lines.append("}")
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("config", type=Path, help="task graph YAML file")
    p.add_argument("-o", "--out", type=Path, default=HERE / "out")
    args = p.parse_args(argv)

    try:
        graph = model.load(args.config)
    except model.GraphError as e:
        print(f"error: {args.config}: {e}", file=sys.stderr)
        return 1

    args.out.mkdir(parents=True, exist_ok=True)
    env = make_env()
    outputs = {
        "task_types.h": "task_types.h.j2",
        "maketasks.c": "maketasks.c.j2",
    }
    written = []
    for filename, template in outputs.items():
        text = env.get_template(template).render(graph=graph, filename=filename)
        (args.out / filename).write_text(text, newline="\n")
        written.append(args.out / filename)
        print(f"wrote {args.out / filename}")
    clang_format(written)
    (args.out / "expected.dot").write_text(dot(graph), newline="\n")
    print(f"wrote {args.out / 'expected.dot'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
