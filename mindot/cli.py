"""MindOT CLI - Command Line Interface."""

import argparse
import sys
from mindot import decompose
from mindot.logging import setup_logging


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="MindOT - Mind Operating Technology"
    )
    parser.add_argument(
        "task",
        type=str,
        help="The task to decompose"
    )
    parser.add_argument(
        "--depth",
        type=int,
        default=3,
        help="Depth of decomposition (default: 3)"
    )
    parser.add_argument(
        "--log-level",
        type=str,
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.log_level)
    
    # Decompose task
    result = decompose(args.task, depth=args.depth)
    
    # Print result
    print(result)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
