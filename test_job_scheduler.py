import json
import unittest
from dataclasses import FrozenInstanceError

from job_scheduler import Job, State, InvalidTransition


class JobTests(unittest.TestCase):
    def test_success(self):
        queued = Job("compile")
        running = queued.start()
        self.assertEqual(running.attempts, 1)
        self.assertEqual(running.succeed().state, State.SUCCEEDED)
        self.assertEqual(queued.state, State.QUEUED)
        self.assertEqual(queued.attempts, 0)

    def test_retry_then_success(self):
        job = Job("test", max_retries=2).start().fail()
        self.assertEqual(job.state, State.QUEUED)
        self.assertEqual(job.attempts, 1)
        job = job.start().succeed()
        self.assertEqual(job.state, State.SUCCEEDED)
        self.assertEqual(job.attempts, 2)

    def test_exhaustion(self):
        job = Job("test", max_retries=2)
        for _ in range(3):
            job = job.start().fail()
        self.assertEqual(job.state, State.FAILED)
        self.assertEqual(job.attempts, 3)
        with self.assertRaises(InvalidTransition):
            job.start()

    def test_no_retry_by_default(self):
        self.assertEqual(Job("x").start().fail().state, State.FAILED)

    def test_non_retryable_failure(self):
        job = Job("x", max_retries=5).start().fail(retryable=False)
        self.assertEqual(job.state, State.FAILED)
        self.assertEqual(job.attempts, 1)

    def test_invalid_transitions(self):
        queued = Job("x")
        running = queued.start()
        for job, op in [(queued, "succeed"), (queued, "fail"),
                        (running, "start"), (running.succeed(), "start"),
                        (running.fail(), "succeed"), (running.succeed(), "fail")]:
            with self.subTest(state=job.state, operation=op):
                with self.assertRaises(InvalidTransition):
                    getattr(job, op)()

    def test_roundtrip_every_state(self):
        queued = Job("x", max_retries=1)
        running = queued.start()
        retried = running.fail()
        for job in [queued, running, running.succeed(), retried,
                    retried.start().fail()]:
            self.assertEqual(Job.from_json(job.to_json()), job)

    def test_restored_retry_budget(self):
        job = Job("x", max_retries=1).start().fail()
        restored = Job.from_json(job.to_json())
        self.assertEqual(restored.start().fail().state, State.FAILED)

    def test_invalid_snapshot(self):
        base = json.loads(Job("x").to_json())
        for patch in [{"version": 2}, {"version": True}, {"attempts": 2},
                      {"attempts": True}, {"max_retries": -1}, {"job_id": ""},
                      {"state": "RUNNING"}, {"state": "UNKNOWN"},
                      {"extra": 1}, {"attempts": 1}]:
            with self.subTest(patch=patch):
                with self.assertRaises(ValueError):
                    Job.from_json(json.dumps(dict(base, **patch)))

    def test_invalid_parameters(self):
        for value in [-1, True, 1.5, "1"]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    Job("x", max_retries=value)

    def test_immutable(self):
        with self.assertRaises(FrozenInstanceError):
            Job("x").attempts = 1


if __name__ == "__main__":
    unittest.main()
