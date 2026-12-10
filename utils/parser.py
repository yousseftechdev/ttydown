class Parser:
    def __init__(self, inputFile):
        self.inputFile = inputFile

    def parse(self):
        headingPrefixes = ('#', '##', '###', '####', '#####', '######')
        unorderedListPrefixes = ('-', '*')

        with open(self.inputFile, 'r') as file:
            lines = file.read().splitlines()
        
        parsedLines = []
        for line in lines:
            parts = line.split(' ', 1)
            prefix = parts[0]
            content = parts[1] if len(parts) > 1 else ''

            if prefix in headingPrefixes and content:
                type = f'h{len(prefix)}'
                parsedLines.append((content, type))
            elif prefix in unorderedListPrefixes and content:
                type = 'ul'
                parsedLines.append((content, type))
            else:
                parsedLines.append((content, 'p'))

        return parsedLines