"""Local filesystem capacity check."""
from pathlib import Path
import shutil
import math

def assess(total,free,warning=20,critical=10):
    if not 0<critical<warning<100: raise ValueError("Expected 0 < critical < warning < 100")
    if not all(math.isfinite(x) for x in (total,free)) or total<=0 or not 0<=free<=total: raise ValueError("Invalid capacity")
    ratio=free/total*100
    return {"total_bytes":total,"free_bytes":free,"free_pct":round(ratio,2),
            "status":"CRITICAL" if ratio<=critical else "WARNING" if ratio<=warning else "OK"}

def local_disk(path,warning=20,critical=10):
    resolved=Path(path).resolve(strict=True)
    total,_,free=shutil.disk_usage(resolved)
    return assess(total,free,warning,critical)
