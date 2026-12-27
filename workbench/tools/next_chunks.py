#!/usr/bin/env python3
"""Print the next N chunks that were not launched yet (from launched.txt) and mark them launched.

Usage: next_chunks.py N       -> lines 'R042 DP122,DP123,DP124'
       next_chunks.py --relaunch R0xx ...   (mark as launched again; prints their incomplete products)
"""
import json
import os
import sys

S = os.environ.get("FS_SCRATCH") or sys.exit("set FS_SCRATCH to your scratch directory (no shared default under /tmp)")
chunks = json.load(open(f"{S}/rev-chunks.json"))
launched = [l.strip() for l in open(f"{S}/launched.txt") if l.strip()]
if sys.argv[1] == "--relaunch":
    for n in sys.argv[2:]:
        todo = [p for p in chunks[n] if not os.path.exists(f"{S}/rev-out/{p}.json")]
        print(n, ",".join(todo))
    sys.exit(0)
k = int(sys.argv[1])
out = []
for n in chunks:
    if n not in launched and len(out) < k:
        out.append(n)
open(f"{S}/launched.txt", "a").write("".join(n + "\n" for n in out))
for n in out:
    print(n, ",".join(chunks[n]))
print(f"({len(launched) + len(out)} of {len(chunks)} chunks launched)")
