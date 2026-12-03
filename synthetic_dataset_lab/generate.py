from __future__ import annotations

import argparse
import json
from pathlib import Path
import random

from .environment import ACTIONS, make_task, shortest_solution
from .verifier import verify_trajectory


def create_candidate(task_seed: int, attempt: int, generator_seed: int) -> tuple[str, list[str]]:
    task = make_task(task_seed)
    solution = shortest_solution(task)
    if solution is None:
        raise RuntimeError(f"reference solver found no solution for seed {task_seed}")

    rng = random.Random(generator_seed + task_seed * 1009 + attempt)
    draw = rng.random()
    if draw < 0.40:
        return "reference_solver", solution
    if draw < 0.65:
        return "truncated_solution", solution[:-1]
    if draw < 0.85:
        actions = solution.copy()
        index = rng.randrange(len(actions))
        replacements = [action for action in ACTIONS if action != actions[index]]
        actions[index] = rng.choice(replacements)
        return "noisy_solver", actions
    if draw < 0.95:
        return "post_goal_spam", solution + ["fill_A"]
    return "empty_response", []


def generate_dataset(output_dir: Path, tasks: int, attempts: int, seed: int) -> dict[str, object]:
    if tasks <= 0 or attempts <= 0:
        raise ValueError("tasks and attempts must both be positive")

    output_dir.mkdir(parents=True, exist_ok=True)
    accepted: list[dict[str, object]] = []
    rejected: list[dict[str, object]] = []

    for task_seed in range(seed, seed + tasks):
        task = make_task(task_seed)
        for attempt in range(attempts):
            policy, actions = create_candidate(task_seed, attempt, seed)
            result = verify_trajectory(task, actions)
            record: dict[str, object] = {
                "id": f"seed-{task_seed}-attempt-{attempt}",
                "task": task.to_dict(),
                "prompt": (
                    f"Use the {task.capacity_a}-L jug A and {task.capacity_b}-L jug B "
                    f"to leave exactly {task.goal} L in either jug."
                ),
                "policy": policy,
                "actions": actions,
                "verification": result.to_dict(),
            }
            (accepted if result.passed else rejected).append(record)

    _write_jsonl(output_dir / "accepted.jsonl", accepted)
    _write_jsonl(output_dir / "rejected.jsonl", rejected)
    summary: dict[str, object] = {
        "generator": "seeded synthetic policies; no language model was called",
        "generator_seed": seed,
        "tasks": tasks,
        "attempts_per_task": attempts,
        "total_attempts": len(accepted) + len(rejected),
        "accepted": len(accepted),
        "rejected": len(rejected),
        "pass_rate": round(len(accepted) / (len(accepted) + len(rejected)), 4),
        "rejection_reasons": _count_reasons(rejected),
    }
    (output_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return summary


def _write_jsonl(path: Path, records: list[dict[str, object]]) -> None:
    content = "".join(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n" for record in records)
    path.write_text(content, encoding="utf-8")


def _count_reasons(records: list[dict[str, object]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for record in records:
        verification = record["verification"]
        if not isinstance(verification, dict) or not isinstance(verification.get("reason"), str):
            raise ValueError("record is missing a verification reason")
        reason = verification["reason"]
        counts[reason] = counts.get(reason, 0) + 1
    return dict(sorted(counts.items()))


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a verifier-filtered water-jug dataset.")
    parser.add_argument("--tasks", type=int, default=12)
    parser.add_argument("--attempts", type=int, default=8)
    parser.add_argument("--seed", type=int, default=19)
    parser.add_argument("--output", type=Path, default=Path("data"))
    args = parser.parse_args()
    summary = generate_dataset(args.output, args.tasks, args.attempts, args.seed)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
