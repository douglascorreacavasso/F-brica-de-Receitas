"""Regression of the same UI exercised by packaged native builds."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from desktop import App,tk
from desktop_smoke import run_ui
print(json.dumps(run_ui(App,tk),ensure_ascii=False))
