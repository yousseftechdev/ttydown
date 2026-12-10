class Parser:
    def __init__(self, inputFile):
        self.inputFile = inputFile

    def parse(self):
        headingPrefixes = ('#', '##', '###', '####', '#####', '######')
        with open(self.inputFile, 'r') as file:
            lines = file.read().splitlines()
        
        parsedLines = []
        for line in lines:
            parts = line.split(' ', 1)
            prefix = parts[0]
            content = parts[1]

            if prefix in headingPrefixes and content:
                type = f'h{len(prefix)}'
                parsedLines.append((content, type))
            else:
                parsedLines.append((content, 'p'))

        return parsedLines