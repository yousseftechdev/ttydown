import sys
import argparse
from pathlib import Path

from utils.parser import Parser
from utils.renderer import Renderer
from utils.tuiRenderer import TuiRenderer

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
        "--tui",
        action="store_true",
        help="Print ANSI-formatted output to stdout instead of opening the TUI",
    )
    cmdparser.add_argument(
        '-na', '--no-ansi',
        action='store_true',
        help='Disable ANSI color and formatting output'
    )
    cmdparser.add_argument(
        '-d', '--debug',
        action='store_true',
        help='Enable debug prints left in the code',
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
        parsed = Parser(inputFile=args.file, debugMode=args.debug).parse()
    except OSError as exc:
        print(f'ttydown: {args.file}: {exc.strerror or exc}', file=sys.stderr)
        return 1

    if args.tui:
        try:
            TuiRenderer(parsed).render()
        except:
            return 0

    useAnsi = False if args.no_ansi else None
    Renderer(parsedLines=parsed, debugMode=args.debug, useAnsi=useAnsi).render()
    return 0

if __name__ == '__main__':
    raise SystemExit(main())