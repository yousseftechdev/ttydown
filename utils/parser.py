class Parser:
    def __init__(self, inputFile):
        self.inputFile = inputFile

    def parse(self):
        with open(self.inputFile, 'r') as file:
            fileContent = file.read()
        return fileContent.split('\n')