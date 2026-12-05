"""Lot 209: strict local manifest audit, no claim of external authenticity."""
from pathlib import Path,PurePosixPath
from hashlib import sha256
import re

def audit_manifest(root):
    root=Path(root).resolve(); manifest=root/'SHA256SUMS.txt'; declared={}
    for line in manifest.read_text(encoding='utf-8').splitlines():
        m=re.fullmatch(r'([a-f0-9]{64})  (.+)',line)
        if not m:raise ValueError('invalid manifest line')
        digest,name=m.groups();p=PurePosixPath(name)
        if p.is_absolute() or '..' in p.parts or name!=p.as_posix() or name in declared or name=='SHA256SUMS.txt' or '\\' in name:raise ValueError('invalid/duplicate path')
        declared[name]=digest
    actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc' and p.name!='SHA256SUMS.txt'}
    missing=sorted(set(declared)-actual);extra=sorted(actual-set(declared));mismatch=[]
    for name in sorted(set(declared)&actual):
        p=root/name
        if p.is_symlink() or not p.resolve().is_relative_to(root) or sha256(p.read_bytes()).hexdigest()!=declared[name]:mismatch.append(name)
    return dict(declared=len(declared),verified=len(declared)-len(missing)-len(mismatch),missing=missing,extra=extra,mismatch=mismatch,status='PASS' if not(missing or extra or mismatch) else 'FAIL')
