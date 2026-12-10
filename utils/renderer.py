class Renderer:
    def __init__(self, parsedLines):
        self.parsedLines = parsedLines

    def render(self):
        for line in self.parsedLines:
            print(line)