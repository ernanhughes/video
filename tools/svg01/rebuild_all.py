"""Regenerate all SVGs after HDR fix + rebuild previews."""
import runpy
import sys

sys.path.insert(0, "tools/svg01")
runpy.run_path("tools/svg01/generate.py", run_name="__main__")
runpy.run_path("tools/svg01/build_set.py", run_name="__main__")
runpy.run_path("tools/svg01/previews.py", run_name="__main__")
print("ALL REBUILT")
