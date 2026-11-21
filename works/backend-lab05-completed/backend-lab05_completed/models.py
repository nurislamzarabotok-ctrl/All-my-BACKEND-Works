"""What we keep: the Task dataclass."""

from dataclasses import dataclass


@dataclass
class Task:
    id: int
    title: str
    done: bool = False
