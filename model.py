"""Model layer: load a task-graph YAML into dataclasses and validate it."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List

import yaml


class Name:
    """Case-agnostic identifier (after Wallez): split into word tokens once,
    then render in whatever convention the target needs."""

    def __init__(self, raw: str):
        # Split on underscores/hyphens/spaces and on camelCase boundaries.
        spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", raw)
        self.words = [w.lower() for w in re.split(r"[_\-\s]+", spaced) if w]
        if not self.words:
            raise ValueError(f"empty name: {raw!r}")

    def snake(self) -> str:
        return "_".join(self.words)

    def upper(self) -> str:
        return self.snake().upper()

    def camel(self) -> str:
        return self.words[0] + "".join(w.capitalize() for w in self.words[1:])

    def __str__(self) -> str:
        return self.snake()


@dataclass
class Task:
    name: Name
    after: List[str] = field(default_factory=list)

    @property
    def enum(self) -> str:
        return f"task_type_{self.name.snake()}"

    @property
    def var(self) -> str:
        return f"t_{self.name.snake()}"


@dataclass
class TaskGraph:
    name: Name
    tasks: Dict[str, Task]

    def edges(self):
        """(before, after) pairs, sorted for stable output."""
        return sorted((dep, t) for t, task in self.tasks.items() for dep in task.after)


class GraphError(Exception):
    pass


def load(path: Path) -> TaskGraph:
    data = yaml.safe_load(Path(path).read_text())
    tasks = {}
    for raw_name, spec in (data.get("tasks") or {}).items():
        spec = spec or {}
        key = Name(raw_name).snake()
        if key in tasks:
            raise GraphError(f"duplicate task (after normalising names): {key}")
        tasks[key] = Task(Name(raw_name), [Name(a).snake() for a in spec.get("after", [])])
    graph = TaskGraph(Name(data.get("graph", Path(path).stem)), tasks)
    validate(graph)
    return graph


def validate(graph: TaskGraph) -> None:
    for task in graph.tasks.values():
        for dep in task.after:
            if dep not in graph.tasks:
                raise GraphError(f"task '{task.name}' depends on unknown task '{dep}'")
    cycle = find_cycle(graph)
    if cycle:
        raise GraphError("dependency cycle: " + " -> ".join(cycle))


def find_cycle(graph: TaskGraph):
    """Three-colour DFS. Returns the cycle as a list of names, or None.

    Edges point from a task to the tasks it unlocks (dep -> task), matching
    the direction of scheduler_addunlock.
    """
    unlocks: Dict[str, List[str]] = {t: [] for t in graph.tasks}
    for before, after in graph.edges():
        unlocks[before].append(after)

    UNVISITED, ACTIVE, FINISHED = 0, 1, 2
    state = {t: UNVISITED for t in graph.tasks}
    stack: List[str] = []

    def visit(u: str):
        state[u] = ACTIVE
        stack.append(u)
        for v in unlocks[u]:
            if state[v] == ACTIVE:  # back edge -> cycle
                return stack[stack.index(v):] + [v]
            if state[v] == UNVISITED:
                found = visit(v)
                if found:
                    return found
        stack.pop()
        state[u] = FINISHED
        return None

    for t in graph.tasks:
        if state[t] == UNVISITED:
            found = visit(t)
            if found:
                return found
    return None
