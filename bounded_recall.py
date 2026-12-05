"""Independent MIT bounded complete-turn retrieval prototype."""
from itertools import islice
import re
from context_budget import Turn, recent_context

def bounded_recall(scope, history, system, current, count, limit, reserve,
                   page_limit=100, char_limit=120000, prompt_chars=24000,
                   recent=3, older=8, followups=False):
    """Return prompt, included positions, omitted positions and counter calls.

    Caller authenticates scope and supplies a model-specific counter.
    Reject oversized pages rather than silently truncating history.
    """
    for value, low, high in ((page_limit,1,500),(char_limit,1,500000),
                             (prompt_chars,1,120000),(recent,1,12),(older,0,16)):
        if type(value) is not int or not low <= value <= high:
            raise ValueError("invalid retrieval bound")
    if type(followups) is not bool:
        raise ValueError("invalid followups flag")
    rows = list(islice(history, page_limit+1))
    if len(rows)>page_limit:
        raise ValueError("page limit exceeded")
    # Validate all rows with a constant counter before actual tokenization.
    recent_context(scope, [], system, current, lambda _: 0, limit, reserve)
    prev=-1
    chars=len(system)+len(current)
    for row in rows:
        if not isinstance(row,Turn) or row.scope!=scope:
            raise ValueError("scope mismatch")
        if type(row.position) is not int or row.position<=prev:
            raise ValueError("invalid ordering")
        if not isinstance(row.user,str) or not isinstance(row.assistant,str):
            raise ValueError("invalid turn")
        prev=row.position
        chars+=len(row.user)+len(row.assistant)
        if chars>char_limit:
            raise ValueError("history character limit exceeded")
    if chars>char_limit:
        raise ValueError("history character limit exceeded")
    calls=0
    def attempt(selected):
        nonlocal calls
        if len(system)+len(current)+sum(len(r.user)+len(r.assistant) for r in selected)>prompt_chars:
            return None
        payload=[{"role":"system","content":system}]
        for r in selected:
            payload.extend([{"role":"user","content":r.user},{"role":"assistant","content":r.assistant}])
        payload.append({"role":"user","content":current})
        calls+=1
        n=count(payload)
        if type(n) is not int or n<0:
            raise ValueError("invalid token count")
        return payload if n+reserve<=limit else None
    def finish(selected,payload):
        ids=tuple(r.position for r in selected)
        chosen=set(ids)
        return payload,ids,tuple(r.position for r in rows if r.position not in chosen),calls
    payload=attempt(rows)
    if payload is not None:
        return finish(rows,payload)
    selected=rows[-recent:]
    payload=attempt(selected)
    if payload is None:
        raise ValueError("recent turns exceed budget")
    words=lambda s:set(re.findall(r"[^\W_]+",s.casefold()))
    query=words(current)
    candidates=0
    for index in range(len(rows)-recent-1, -1, -1):
        row=rows[index]
        if candidates>=older:
            break
        if not query & words(row.user+" "+row.assistant):
            continue
        candidates+=1
        group=[row]
        # Preserve an adjacent explicit correction as evidence, not as a
        # verified fact. Never cross the supplied scoped page.
        if followups and index+1<len(rows):
            successor=rows[index+1]
            if re.match(r"(?i)^\s*(?:нет\b|исправление\b|поправка\b|no\b|correction\b|actually\b)",successor.user):
                group.append(successor)
        merged={r.position:r for r in selected+group}
        trial=sorted(merged.values(),key=lambda r:r.position)
        result=attempt(trial)
        if result is not None:
            selected,payload=trial,result
    return finish(selected,payload)
