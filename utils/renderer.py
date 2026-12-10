class Renderer:
    def __init__(self, parsedData):
        self.parsedData = parsedData

    def render(self):
        for i in range(len(self.parsedData)):
            print(self.parsedData[i])