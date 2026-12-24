"""Explicit offline development command."""
import argparse
import json
from .experiment import run
from .fixtures import VERSIONS
from .learner import POLICIES


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True)
    parser.add_argument("--receipt", required=True)
    parser.add_argument("--fixture", choices=VERSIONS, required=True)
    parser.add_argument("--policy", choices=POLICIES, required=True)
    parser.add_argument("--environment-seed", type=int, required=True)
    parser.add_argument("--policy-seed", type=int, required=True)
    parser.add_argument("--target", type=int, required=True)
    parser.add_argument("--m", type=int, default=8)
    parser.add_argument("--epsilon", type=float, default=.1)
    args = parser.parse_args()
    result = run(args.db, args.receipt, name=args.fixture, policy=args.policy,
                 environment_seed=args.environment_seed, policy_seed=args.policy_seed,
                 target=args.target, m=args.m, epsilon=args.epsilon)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
