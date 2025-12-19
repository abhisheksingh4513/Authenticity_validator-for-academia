from __future__ import annotations
import hashlib
from typing import BinaryIO

CHUNK = 1024 * 1024

def sha256_fileobj(fileobj: BinaryIO) -> str:
    hasher = hashlib.sha256()
    pos = None
    try:
        pos = fileobj.tell()
    except Exception:
        pos = None
    while True:
        data = fileobj.read(CHUNK)
        if not data:
            break
        hasher.update(data)
    # reset
    try:
        if pos is not None:
            fileobj.seek(pos)
        else:
            fileobj.seek(0)
    except Exception:
        pass
    return hasher.hexdigest()
