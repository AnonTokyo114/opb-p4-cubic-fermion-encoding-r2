#!/usr/bin/env python3
"""Run the task-provided check.py on submission/ (or a directory argument).

On Windows, os.O_NONBLOCK / os.O_NOFOLLOW are cleared for compatibility with the
unmodified official checker. On Linux you can also use the official command
directly; see README.md.
"""
import os
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import ROOT, TASK_DIR, SUBMISSION_DIR  # noqa: E402

os.O_NONBLOCK = 0
if not hasattr(os, "O_NOFOLLOW"):
    os.O_NOFOLLOW = 0

target = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else SUBMISSION_DIR
sys.argv = ["check.py", str(target)]
runpy.run_path(str(TASK_DIR / "check.py"), run_name="__main__")
