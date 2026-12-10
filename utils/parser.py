class Parser:
    def __init__(self, inputFile):
        self.inputFile = inputFile

    def parse(self):
        with open(self.inputFile, 'r') as file:
            fileContent = file.read()
        lines = fileContent.split('\n')
        parsedLines = []
        for line in lines:
            if line.split(' ')[0] == '#':
                parsedLines.append((" ".join(line.split(' ')[1:]), "h1"))
            elif line.split(' ')[0] == '##':
                parsedLines.append((" ".join(line.split(' ')[1:]), "h2"))
            elif line.split(' ')[0] == '###':
                parsedLines.append((" ".join(line.split(' ')[1:]), "h3"))
            elif line.split(' ')[0] == '####':
                parsedLines.append((" ".join(line.split(' ')[1:]), "h4"))
            elif line.split(' ')[0] == '#####':
                parsedLines.append((" ".join(line.split(' ')[1:]), "h5"))
            elif line.split(' ')[0] == '######':
                parsedLines.append((" ".join(line.split(' ')[1:]), "h6"))

        return parsedLines