# SWIFT-TaskGraphGen
## Scratch spike

YAML task graph -> SWIFT-style C (`scheduler_addtask` / `scheduler_addunlock`) via Jinja2.

```sh
python -m venv .venv
.venv/Scripts/pip install -e ".[format]"     # Windows; .venv/bin/pip on Linux
.venv/Scripts/python generate.py hydro.yml   # validate + DFS cycle check, render out/
.venv/Scripts/python generate.py cyclic.yml  # should fail with the cycle
wsl -e make                                  # compile against stub/, diff DAGs, clang-format check
```

Templates own structure; clang-format (pinned to WSL's 21.1.8) owns line-wrapping,
since wrapping depends on identifier lengths and can't be decided in a template.
