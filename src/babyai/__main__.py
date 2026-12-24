"""Command line entry point; no external access."""
import argparse
import json
from pathlib import Path

from .agent import POLICIES
from .experiment import run

def main() -> None:
    parser = argparse.ArgumentParser(description="Bounded online learning in a synthetic environment")
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--policy", choices=POLICIES, default="least-visited")
    parser.add_argument("--steps", type=int, default=1000, help="Total experience budget, including persisted steps")
    args = parser.parse_args()
    print(json.dumps(run(args.db, seed=args.seed, policy=args.policy, steps=args.steps), indent=2))

if __name__ == "__main__":
    main()
