import sys
import argparse
from pathlib import Path

from utils.parser import Parser
from utils.renderer import Renderer

__version__ = '1.0'

def commandParserSetup():
    cmdparser = argparse.ArgumentParser(
        prog='ttydown',
        description='cat command but for markdown files',
        epilog='Check repo (https://github.com/yousseftechdev/ttydown) for documentation and source code.'
    )
    cmdparser.add_argument(
        'file',
        type=Path,
        help='Markdown file to display'
    )
    cmdparser.add_argument(
        '-na', '--no-ansi',
        action='store_true',
        help='Disable ANSI color and formatting output'
    )
    cmdparser.add_argument(
        '-d', '--debug',
        action='store_true',
        help='Print parsed AST tuples instead of rendering',
    )
    cmdparser.add_argument(
        '-v', '--version',
        action='version',
        help=f'%(prog)s {__version__}'
    )

    return cmdparser

def main():
    args = commandParserSetup().parse_args()

    if not args.file.is_file():
        print(f'ttydown: {args.file}: No such file', file=sys.stderr)
        return 1
    try:
        parsed = Parser(args.file).parse()
    except OSError as exc:
        print(f'ttydown: {args.file}: {exc.strerror or exc}', file=sys.stderr)
        return 1

    if args.debug:
        for entry in parsed:
            print(entry)
        return 0

    useAnsi = False if args.no_ansi else None
    Renderer(parsed, useAnsi=useAnsi).render()
    return 0

if __name__ == '__main__':
    raise SystemExit(main())