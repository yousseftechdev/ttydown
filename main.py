from utils.parser import Parser
from utils.renderer import Renderer
from sys import argv

def main():
    parser = Parser(argv[1])
    renderer = Renderer(parser.parse())
    renderer.render()

if __name__ == "__main__":
    main()