"""Portable, deterministic job state transitions; no execution or external I/O."""
from dataclasses import dataclass, replace
from enum import Enum
import json


class State(str, Enum):
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    SUCCEEDED = "SUCCEEDED"
    FAILED = "FAILED"


class InvalidTransition(ValueError):
    """The requested operation is not valid for this job state."""


@dataclass(frozen=True)
class Job:
    """Attempts count starts, including the first; retries exclude the first."""
    job_id: str
    max_retries: int = 0
    attempts: int = 0
    state: State = State.QUEUED

    def __post_init__(self):
        if not isinstance(self.job_id, str) or not self.job_id.strip():
            raise ValueError("job_id must be a nonempty string")
        if type(self.max_retries) is not int or self.max_retries < 0:
            raise ValueError("max_retries must be a nonnegative integer")
        if type(self.attempts) is not int or not 0 <= self.attempts <= self.max_retries + 1:
            raise ValueError("invalid attempt count")
        if not isinstance(self.state, State):
            raise ValueError("invalid state")
        if self.state is State.QUEUED and self.attempts > self.max_retries:
            raise ValueError("queued job has exhausted its attempt budget")
        if self.state is not State.QUEUED and self.attempts == 0:
            raise ValueError("job must start before leaving queue")

    def start(self):
        if self.state is not State.QUEUED:
            raise InvalidTransition("only queued jobs can start")
        return replace(self, state=State.RUNNING, attempts=self.attempts + 1)

    def succeed(self):
        if self.state is not State.RUNNING:
            raise InvalidTransition("only running jobs can succeed")
        return replace(self, state=State.SUCCEEDED)

    def fail(self, retryable=True):
        if self.state is not State.RUNNING:
            raise InvalidTransition("only running jobs can fail")
        if type(retryable) is not bool:
            raise ValueError("retryable must be a boolean")
        next_state = (State.QUEUED if retryable and self.attempts <= self.max_retries
                      else State.FAILED)
        return replace(self, state=next_state)

    def to_json(self):
        """Return a versioned snapshot for storage by the caller."""
        return json.dumps({"version": 1, "job_id": self.job_id,
                           "max_retries": self.max_retries, "attempts": self.attempts,
                           "state": self.state.value}, sort_keys=True)

    @classmethod
    def from_json(cls, snapshot):
        """Validate a snapshot; do not silently reset the retry budget."""
        data = json.loads(snapshot)
        expected = {"version", "job_id", "max_retries", "attempts", "state"}
        if not isinstance(data, dict) or set(data) != expected:
            raise ValueError("invalid snapshot fields")
        if type(data["version"]) is not int or data["version"] != 1:
            raise ValueError("unsupported snapshot version")
        return cls(job_id=data["job_id"], max_retries=data["max_retries"],
                   attempts=data["attempts"], state=State(data["state"]))
