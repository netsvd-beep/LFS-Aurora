"""Conservative artifact evidence gate for source-modification work."""
import hashlib
from pathlib import Path

def inspect_paths(paths, root):
    root=Path(root).resolve()
    records=[]
    for raw in paths:
        p=Path(raw).resolve()
        if not p.is_relative_to(root) or not p.is_file():
            continue
        b=p.read_bytes()
        records.append({'path':str(p),'size':len(b),'sha256':hashlib.sha256(b).hexdigest()})
    return records

def has_verified_work(run):
    """Model prose and lifecycle decision records are not execution evidence."""
    return any(e.get('kind')=='verified_work_artifact' and e.get('sha256') and e.get('path') and e.get('verification_passed') is True for e in run.get('evidence',[]))
