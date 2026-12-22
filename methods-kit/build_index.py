import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AREAS = ('preprocessing', 'representation', 'cell-states', 'dynamics', 'spatial-methods', 'generative', 'perturbation-modelling', 'gene-networks', 'developmental-models', 'generalization')
sys.path.insert(0, str(ROOT.parent))
from example_tools import build_index

if __name__ == "__main__":
    sys.exit(build_index(ROOT, AREAS))
