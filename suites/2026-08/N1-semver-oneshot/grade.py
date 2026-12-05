"""One-shot variant: same task and grader as ../D1-semver (the only difference is the run condition, see TASK.md)."""
import os, runpy, sys

runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "D1-semver", "grade.py"), run_name="__main__")
