"""Scoped lexical recall for LFS Aurora; independent MIT prototype."""
import re
from context_budget import recent_context

def recall_context(scope, turns, system, current, count_tokens, limit, reserve,
                   max_recalled=3):
    """Preserve recent turns, then fit relevant older turns with provenance.

    Lexical overlap is not semantic relevance or proof of factual accuracy.
    The caller must authenticate scope and provide a trusted token counter.
    """
    if type(max_recalled) is not int or not 0 <= max_recalled <= 100:
        raise ValueError("invalid recall limit")
    rows = list(turns)
    # Reserve room for recall by starting with the newest complete turn only.
    recent_context(scope, rows, system, current, count_tokens, limit, reserve)
    def words(value):
        return set(re.findall(r"[^\W_]+", value.casefold()))
    query = words(current)
    selected = rows[-1:] if rows else []
    payload, omitted = recent_context(scope, selected, system, current,
                                      count_tokens, limit, reserve)
    if omitted:
        selected = []
    recalled = []
    candidates = sorted(
        ((len(query & words(r.user)), r.position, r) for r in rows[:-1]),
        key=lambda item: (item[0], item[1]), reverse=True)
    for score, _, row in candidates:
        if not score or len(recalled) >= max_recalled:
            break
        trial = sorted(selected + [row], key=lambda r: r.position)
        candidate, dropped = recent_context(scope, trial, system, current,
                                            count_tokens, limit, reserve)
        if not dropped:
            selected, payload = trial, candidate
            recalled.append(row.position)
    # Fill remaining room with recent turns without evicting recalled evidence.
    positions = {r.position for r in selected}
    for row in reversed(rows):
        if row.position in positions:
            continue
        trial = sorted(selected + [row], key=lambda r: r.position)
        candidate, dropped = recent_context(scope, trial, system, current,
                                            count_tokens, limit, reserve)
        if not dropped:
            selected, payload = trial, candidate
            positions.add(row.position)
        else:
            break
    return payload, tuple(sorted(recalled)), tuple(
        r.position for r in rows if r.position not in positions)
