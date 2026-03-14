"""MindOT CLI entry point."""
import sys
from mindot.core import analyze


def main():
    """Main CLI entry point for MindOT."""
    if len(sys.argv) > 1:
        task = " ".join(sys.argv[1:])
        result = analyze(task)
        print(result)
    else:
        print("MindOT - Task Decomposition Engine")
        print("Usage: mindot <task description>")


if __name__ == "__main__":
    main()
