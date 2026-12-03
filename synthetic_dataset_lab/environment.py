from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import random

ACTIONS = ("fill_A", "fill_B", "empty_A", "empty_B", "pour_A_B", "pour_B_A")
MAX_STEPS = 40


@dataclass(frozen=True)
class Task:
    seed: int
    capacity_a: int
    capacity_b: int
    goal: int

    def __post_init__(self) -> None:
        if isinstance(self.seed, bool) or not isinstance(self.seed, int) or self.seed < 0:
            raise ValueError("seed must be a non-negative integer")
        for name, value in (
            ("capacity_a", self.capacity_a),
            ("capacity_b", self.capacity_b),
        ):
            if isinstance(value, bool) or not isinstance(value, int) or not 2 <= value <= 12:
                raise ValueError(f"{name} must be an integer from 2 to 12")
        if isinstance(self.goal, bool) or not isinstance(self.goal, int):
            raise ValueError("goal must be an integer")
        if not 1 <= self.goal < max(self.capacity_a, self.capacity_b):
            raise ValueError("goal must be positive and smaller than the largest capacity")

    def to_dict(self) -> dict[str, int]:
        return {
            "seed": self.seed,
            "capacity_a": self.capacity_a,
            "capacity_b": self.capacity_b,
            "goal": self.goal,
        }


@dataclass(frozen=True)
class State:
    a: int = 0
    b: int = 0

    def to_dict(self) -> dict[str, int]:
        return {"A": self.a, "B": self.b}


def apply_action(task: Task, state: State, action: str) -> State:
    if action not in ACTIONS:
        raise ValueError(f"unknown action: {action!r}")

    a, b = state.a, state.b
    if action == "fill_A":
        a = task.capacity_a
    elif action == "fill_B":
        b = task.capacity_b
    elif action == "empty_A":
        a = 0
    elif action == "empty_B":
        b = 0
    elif action == "pour_A_B":
        amount = min(a, task.capacity_b - b)
        a -= amount
        b += amount
    elif action == "pour_B_A":
        amount = min(b, task.capacity_a - a)
        b -= amount
        a += amount
    return State(a, b)


def is_goal(task: Task, state: State) -> bool:
    return state.a == task.goal or state.b == task.goal


def shortest_solution(task: Task) -> list[str] | None:
    initial = State()
    queue = deque([initial])
    previous: dict[State, tuple[State, str] | None] = {initial: None}

    while queue:
        state = queue.popleft()
        if is_goal(task, state):
            path: list[str] = []
            predecessor = previous[state]
            while predecessor is not None:
                parent, action = predecessor
                path.append(action)
                state = parent
                predecessor = previous[state]
            path.reverse()
            return path
        for action in ACTIONS:
            next_state = apply_action(task, state, action)
            if next_state not in previous:
                previous[next_state] = (state, action)
                queue.append(next_state)
    return None


def make_task(seed: int) -> Task:
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("seed must be a non-negative integer")

    rng = random.Random(seed)
    for _ in range(500):
        capacity_a = rng.randint(3, 10)
        capacity_b = rng.randint(3, 10)
        goal = rng.randint(1, max(capacity_a, capacity_b) - 1)
        task = Task(seed, capacity_a, capacity_b, goal)
        solution = shortest_solution(task)
        if solution is not None and 2 <= len(solution) <= 12:
            return task
    raise RuntimeError(f"could not create a solvable task for seed {seed}")


class Environment:
    def __init__(self) -> None:
        self.task: Task | None = None
        self.state = State()
        self.steps = 0
        self.done = False

    def reset(self, seed: int) -> tuple[Task, State]:
        self.task = make_task(seed)
        self.state = State()
        self.steps = 0
        self.done = False
        return self.task, self.state

    def step(self, action: str) -> tuple[State, bool]:
        if self.task is None:
            raise RuntimeError("reset must be called before step")
        if self.done:
            raise RuntimeError("episode is complete; call reset before stepping again")
        self.state = apply_action(self.task, self.state, action)
        self.steps += 1
        self.done = is_goal(self.task, self.state) or self.steps >= MAX_STEPS
        return self.state, self.done
