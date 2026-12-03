from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from .environment import ACTIONS, MAX_STEPS, State, Task, apply_action, is_goal


@dataclass(frozen=True)
class VerificationResult:
    passed: bool
    reason: str
    steps: int
    final_state: State

    def to_dict(self) -> dict[str, object]:
        return {
            "passed": self.passed,
            "reason": self.reason,
            "steps": self.steps,
            "final_state": self.final_state.to_dict(),
        }


def verify_trajectory(task: Task, actions: Sequence[str]) -> VerificationResult:
    state = State()
    if not isinstance(actions, (list, tuple)):
        return VerificationResult(False, "actions_not_a_sequence", 0, state)
    if len(actions) > MAX_STEPS:
        return VerificationResult(False, "step_limit_exceeded", 0, state)

    for index, action in enumerate(actions):
        if is_goal(task, state):
            return VerificationResult(False, "actions_after_goal", index, state)
        if not isinstance(action, str) or action not in ACTIONS:
            return VerificationResult(False, "invalid_action", index, state)
        state = apply_action(task, state, action)

    if not is_goal(task, state):
        return VerificationResult(False, "goal_not_reached", len(actions), state)
    return VerificationResult(True, "goal_reached", len(actions), state)
