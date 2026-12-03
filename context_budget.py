"""Independent context selection prototype for LFS Aurora (MIT).

The caller supplies authenticated scope, complete chronological turns and
a model-specific rendered-prompt token counter. No storage or model access.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Turn:
    scope: tuple
    position: int
    user: str
    assistant: str

def recent_context(scope, turns, system, current, count_tokens, limit, reserve):
    """Return payload and omitted positions; never split a completed turn."""
    if not isinstance(scope, tuple) or len(scope) != 3 or not all(
        isinstance(x, str) and x for x in scope
    ):
        raise ValueError("invalid scope")
    if type(limit) is not int or type(reserve) is not int or not 0 < reserve < limit:
        raise ValueError("invalid budget")
    if not isinstance(system, str) or not isinstance(current, str):
        raise ValueError("invalid prompt")
    rows = list(turns)
    previous = -1
    for row in rows:
        if not isinstance(row, Turn) or row.scope != scope:
            raise ValueError("scope mismatch")
        if type(row.position) is not int or row.position <= previous:
            raise ValueError("invalid ordering")
        if not isinstance(row.user, str) or not isinstance(row.assistant, str):
            raise ValueError("invalid turn")
        previous = row.position
    def payload(start):
        result = [{"role": "system", "content": system}]
        for row in rows[start:]:
            result.extend([{"role": "user", "content": row.user},
                           {"role": "assistant", "content": row.assistant}])
        return result + [{"role": "user", "content": current}]
    def fits(messages):
        used = count_tokens(messages)
        if type(used) is not int or used < 0:
            raise ValueError("invalid token count")
        return used + reserve <= limit
    start = len(rows)
    selected = payload(start)
    if not fits(selected):
        raise ValueError("mandatory prompt exceeds budget")
    while start:
        candidate = payload(start - 1)
        if not fits(candidate):
            break
        start -= 1
        selected = candidate
    return selected, tuple(row.position for row in rows[:start])
