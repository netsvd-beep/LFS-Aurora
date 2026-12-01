"""Fail-closed causal evidence validation for Aurora lifecycle."""
import hashlib, json
from pathlib import Path

VERSION='aurora-verifier-v2'

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def canonical(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def verification_integrity(r):
    """Check evidence identity and integrity even when verified=False."""
    v=r.get('current_verification') or {}
    path=v.get('artifact')
    if not path or not r.get('model_run_id') or not r.get('last_model_artifact'):
        return False
    try:
        raw=Path(path).read_bytes()
        a=json.loads(raw)
        model=Path(r['last_model_artifact'])
        mh=digest(model)
        return (v.get('digest')==hashlib.sha256(raw).hexdigest()
            and a.get('verified') is v.get('verified')
            and a.get('run_id')==r.get('run_id') and a.get('project_id')==r.get('project_id')
            and a.get('model_run_id')==r.get('model_run_id')==v.get('model_run_id')
            and a.get('model_artifact')==str(model)
            and a.get('model_artifact_sha256')==mh
            and a.get('verifier_version')==VERSION
            and a.get('verification_input_digest')==canonical({'run_id':r.get('run_id'),'project_id':r.get('project_id'),'model_run_id':r.get('model_run_id'),'model_artifact_sha256':mh})
            and a.get('verified_at') and Path(path).stat().st_mtime_ns>=model.stat().st_mtime_ns)
    except (OSError,ValueError,TypeError,KeyError):
        return False

def current(r):
    v=r.get('current_verification') or {}
    path=v.get('artifact')
    if not path or not r.get('model_run_id') or not r.get('last_model_artifact'):
        return False
    try:
        raw=Path(path).read_bytes()
        a=json.loads(raw)
        model=Path(r['last_model_artifact'])
        return (v.get('digest')==hashlib.sha256(raw).hexdigest()
            and v.get('verified') is True and a.get('verified') is True
            and a.get('run_id')==r.get('run_id') and a.get('project_id')==r.get('project_id')
            and a.get('model_run_id')==r.get('model_run_id')==v.get('model_run_id')
            and a.get('model_artifact')==str(model)
            and a.get('model_artifact_sha256')==digest(model)
            and a.get('verifier_version')==VERSION
            and a.get('verification_input_digest')==canonical({'run_id':r.get('run_id'),'project_id':r.get('project_id'),'model_run_id':r.get('model_run_id'),'model_artifact_sha256':digest(model)})
            and a.get('verified_at') and Path(path).stat().st_mtime_ns>=model.stat().st_mtime_ns)
    except (OSError,ValueError,TypeError,KeyError):
        return False

def review_current(parent, child):
    return (child.get('run_id')==parent.get('peer_review_run_id')
        and child.get('parent_artifact')==parent.get('last_model_artifact')
        and child.get('parent_verification')==parent.get('current_verification')
        and (not parent.get('current_verification') or verification_integrity(parent)))
