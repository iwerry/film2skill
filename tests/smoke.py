"""Smoke tests delegate to the v1.1 real-media regression suite."""
import pathlib, subprocess, sys
root=pathlib.Path(__file__).resolve().parents[1]
raise SystemExit(subprocess.call([sys.executable,'-m','unittest','discover','-s',str(root/'tests'),'-p','regression.py','-v']))
