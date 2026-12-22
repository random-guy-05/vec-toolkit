import sys

from build_index import ROOT, item_directories

sys.path.insert(0, str(ROOT.parent))
from example_tools import run_all

if __name__ == "__main__":
    sys.exit(run_all(ROOT, item_directories))
