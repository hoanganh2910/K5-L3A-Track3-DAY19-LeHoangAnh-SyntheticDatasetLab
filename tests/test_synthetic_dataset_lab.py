import json
from pathlib import Path
import tempfile
import unittest

from synthetic_dataset_lab.environment import (
    Environment,
    Task,
    make_task,
    shortest_solution,
)
from synthetic_dataset_lab.generate import generate_dataset
from synthetic_dataset_lab.verifier import verify_trajectory


class EnvironmentTests(unittest.TestCase):
    def test_seed_is_reproducible_and_reference_solution_passes(self) -> None:
        for seed in range(20):
            task = make_task(seed)
            self.assertEqual(task, make_task(seed))
            solution = shortest_solution(task)
            self.assertIsNotNone(solution)
            self.assertTrue(verify_trajectory(task, solution).passed)

    def test_environment_requires_reset_and_stops_after_completion(self) -> None:
        env = Environment()
        with self.assertRaises(RuntimeError):
            env.step("fill_A")

        task, _ = env.reset(0)
        solution = shortest_solution(task)
        self.assertIsNotNone(solution)
        for action in solution:
            _, done = env.step(action)
        self.assertTrue(done)
        with self.assertRaises(RuntimeError):
            env.step("fill_A")

    def test_invalid_seed_and_task_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            make_task(-1)
        with self.assertRaises(ValueError):
            Task(0, 3, 5, 0)


class VerifierTests(unittest.TestCase):
    def setUp(self) -> None:
        self.task = make_task(0)
        self.solution = shortest_solution(self.task)
        self.assertIsNotNone(self.solution)

    def test_rejects_incomplete_invalid_and_overlong_trajectories(self) -> None:
        self.assertEqual(
            verify_trajectory(self.task, self.solution[:-1]).reason,
            "goal_not_reached",
        )
        self.assertEqual(
            verify_trajectory(self.task, ["not_an_action"]).reason,
            "invalid_action",
        )
        self.assertEqual(
            verify_trajectory(self.task, ["fill_A"] * 41).reason,
            "step_limit_exceeded",
        )

    def test_rejects_spam_after_a_correct_answer(self) -> None:
        result = verify_trajectory(self.task, self.solution + ["fill_A"])
        self.assertFalse(result.passed)
        self.assertEqual(result.reason, "actions_after_goal")


class DatasetTests(unittest.TestCase):
    def test_generation_is_counted_and_reproducible(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            first = generate_dataset(output, tasks=6, attempts=8, seed=19)
            accepted = (output / "accepted.jsonl").read_text(encoding="utf-8")
            rejected = (output / "rejected.jsonl").read_text(encoding="utf-8")
            self.assertEqual(first["total_attempts"], 48)
            self.assertEqual(first["accepted"] + first["rejected"], 48)
            self.assertEqual(len(accepted.splitlines()), first["accepted"])
            self.assertEqual(len(rejected.splitlines()), first["rejected"])

            for line in accepted.splitlines():
                record = json.loads(line)
                self.assertTrue(verify_trajectory(
                    Task(**record["task"]), record["actions"]
                ).passed)
            for line in rejected.splitlines():
                record = json.loads(line)
                self.assertFalse(verify_trajectory(
                    Task(**record["task"]), record["actions"]
                ).passed)

            second = generate_dataset(output, tasks=6, attempts=8, seed=19)
            self.assertEqual(first, second)
            self.assertEqual(accepted, (output / "accepted.jsonl").read_text(encoding="utf-8"))
            self.assertEqual(rejected, (output / "rejected.jsonl").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
