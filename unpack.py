#!/usr/bin/env python3
"""Unpack the published replies and verdicts into runs/, so every table can be rebuilt offline. Never overwrites."""
import gzip
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
for packed in sorted((HERE / "published").rglob("*.gz")):
    target = HERE / "runs" / packed.relative_to(HERE / "published").with_suffix("")
    if target.exists():
        print(f"kept      {target.relative_to(HERE)}")
        continue
    target.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(packed) as source, open(target, "wb") as out:
        shutil.copyfileobj(source, out)
    print(f"unpacked  {target.relative_to(HERE)}")
