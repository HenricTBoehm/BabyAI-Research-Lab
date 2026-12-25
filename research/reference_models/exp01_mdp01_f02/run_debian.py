"""Direct entry preserving R01's required Python -I -S -B startup."""

from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from research.reference_models.exp01_mdp01_f02.qualify import main

    sys.exit(main(sys.argv[1:]))
