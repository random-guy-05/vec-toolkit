import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from example_tools import update_outputs

if __name__ == "__main__":
    sys.exit(update_outputs(ROOT))
