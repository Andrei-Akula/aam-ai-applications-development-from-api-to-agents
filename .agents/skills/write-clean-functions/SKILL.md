---
name: write-clean-functions
description: Checklist to apply to any new or edited function before presenting code — single purpose, one abstraction level, intention-revealing names.
---

# Clean Functions Checklist

Write clean code in one pass. Before presenting, check each function you wrote or changed:

1. **One thing** — if describing it needs "and", split it.
2. **One abstraction level** — don't mix orchestration with low-level detail (parsing, raw loops, string building) in one body.
3. **Names over comments** — a comment explaining a block means that block should be a named function.
4. **No duplication** — extract repeated logic.
5. **Stepdown order** — callers above callees, so the file reads top-down.

**Stop when** further extraction would only create one-line wrappers or names no clearer than the code itself.
Match the surrounding code's style. Don't refactor functions you didn't touch.
