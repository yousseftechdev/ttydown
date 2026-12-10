from utils.parser import Parser
from utils.renderer import Renderer
from sys import argv
import argparse

cmdparser = argparse.ArgumentParser(prog="ttydown", description="cat command but for markdown files", epilog="Check repo (https://github.com/yousseftechdev/ttydown) for documentation and source code.")
cmdparser.add_argument("file", help="ttydown <FILE NAME>  -  File to be displayed")
# cmdparser.parse_args(argv[1:])

def main():
    parser = Parser(cmdparser.parse_args(argv[1:]).file)
    renderer = Renderer(parser.parse())
    renderer.render()

if __name__ == "__main__":
    main()