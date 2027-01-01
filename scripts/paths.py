"""Shared paths for the Problem 4 reproduction scripts.

Place the task-package files (`check.py`, downloaded by you from the gated
Hugging Face package and not redistributed here) in `task_package/` at the
repository root, or point TASK_DIR at the folder that contains them.
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASK_DIR = Path(os.environ.get("TASK_DIR", ROOT / "task_package")).resolve()
SUBMISSION_DIR = ROOT / "submission"

if str(TASK_DIR) not in sys.path:
    sys.path.insert(0, str(TASK_DIR))
