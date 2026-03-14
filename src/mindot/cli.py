"""CLI module for MindOT."""
import argparse
import sys
from . import decompose, evaluate


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog='mindot',
        description='MindOT - Mind-powered Task Decomposition'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Decompose command
    decompose_parser = subparsers.add_parser(
        'decompose',
        help='Decompose a task into sub-tasks'
    )
    decompose_parser.add_argument('task', help='Task to decompose')
    decompose_parser.add_argument(
        '--depth', '-d',
        type=int,
        default=3,
        help='Decomposition depth (default: 3)'
    )
    decompose_parser.add_argument(
        '--context', '-c',
        help='Additional context'
    )
    
    # Evaluate command
    evaluate_parser = subparsers.add_parser(
        'evaluate',
        help='Evaluate task feasibility and priority'
    )
    evaluate_parser.add_argument('task', help='Task to evaluate')
    evaluate_parser.add_argument(
        '--context', '-c',
        help='Additional context'
    )
    
    args = parser.parse_args()
    
    if args.command == 'decompose':
        result = decompose(args.task, depth=args.depth, context=args.context)
        print(result)
    elif args.command == 'evaluate':
        result = evaluate(args.task, context=args.context)
        print(result)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()
