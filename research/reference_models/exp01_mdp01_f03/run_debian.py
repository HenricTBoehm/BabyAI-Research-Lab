"""Direct entry preserving F02's Debian Python startup flags."""

from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from research.reference_models.exp01_mdp01_f03.qualify import main

    sys.exit(main(sys.argv[1:]))
