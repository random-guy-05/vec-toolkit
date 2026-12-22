import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from example_tools import run_all

if __name__ == "__main__":
    sys.exit(run_all(ROOT))
