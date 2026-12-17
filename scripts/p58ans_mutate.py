#!/usr/bin/env python3
"""Thin wrapper: `python3 -u scripts/p58ans_mutate.py` -> scripts/p58-ans_mutate.py."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.exit(subprocess.call([sys.executable, "-u", os.path.join(ROOT, "scripts", "p58-ans_mutate.py")]
                         + sys.argv[1:]))
