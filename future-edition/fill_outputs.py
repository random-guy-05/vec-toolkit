import sys
from build_index import ROOT, AREAS
from example_tools import update_outputs

if __name__ == "__main__":
    sys.exit(update_outputs(ROOT, AREAS))
