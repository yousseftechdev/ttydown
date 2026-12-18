import re

class Parser:
    g_headingPrefixes = ('#', '##', '###', '####', '#####', '######')
    g_listPrefixes = ('-', '*')
    g_orderedListPattern = re.compile(r'^(\d+)\.\s+(.*)$')
    g_formatRegexPattern = re.compile(r'(\*\*.*?\*\*|_[^_]+_|~~.*?~~|`[^`]+`)')
    

    def __init__(self, inputFile):
        self.inputFile = inputFile
        print(self.g_formatRegexPattern.split("_**regex debug message**_"))

    # New _parseInline(), parses recursively for nested formatting
    def _parseInline(self, text):
        tokens = []
        for part in self.g_formatRegexPattern.split(text):
            if not part:
                continue
            if part.startswith('**') and part.endswith('**') and len(part) > 4:
                tokens.append((self._parseInline(part[2:-2]), "b"))
            elif part.startswith('_') and part.endswith('_') and len(part) > 2:
                tokens.append((self._parseInline(part[1:-1]), "i"))
            elif part.startswith('~~') and part.endswith('~~') and len(part) > 4:
                tokens.append((self._parseInline(part[2:-2]), "s"))
            elif part.startswith('`') and part.endswith('`') and len(part) > 2:
                tokens.append((part[1:-1], "code"))
            else:
                tokens.append((part, "text"))
        
        # print(tokens)
        return tuple(tokens)

    # Deprecated function
    # def _parseInline(self, text):
    #     tokens = []
    #     for part in self.g_formatRegexPattern.split(text):
    #         if not part:
    #             continue
    #         if part.startswith('**') and part.endswith('**') and len(part) > 4:
    #             tokens.append((part[2:-2], "b"))
    #         elif part.startswith('_') and part .endswith('_') and len(part) > 2:
    #             tokens.append((part[1:-1], "i"))
    #         elif part.startswith('~~') and part .endswith('~~') and len(part) > 4:
    #             tokens.append((part[2:-2], "s"))
    #         elif part.startswith('`') and part .endswith('`') and len(part) > 2:
    #             tokens.append((part[1:-1], "code"))
    #         else:
    #             tokens.append((part, "text"))
    #     # print(tokens)
    #     return tuple(tokens)

    def _parseLine(self, line, orderedListCounter=0):
        stripped = line.strip()
        if not stripped:
            return None

        # Match and check if line is part of an ordered list
        orderedListMatch = self.g_orderedListPattern.match(line)
        if orderedListMatch:
            rest = orderedListMatch.group(2)
            return (self._parseInline(rest), 'ol', orderedListCounter)

        parts = line.split(" ", 1)
        prefix, rest = parts[0], (parts[1] if len(parts) > 1 else "")

        if prefix in self.g_headingPrefixes and rest:
            return (self._parseInline(rest), f'h{len(prefix)}')
        if prefix in self.g_listPrefixes and rest:
            return (self._parseInline(rest), 'ul')
        if prefix == '>' and rest:
            return (self._parseInline(rest), 'quote')

        return (self._parseInline(line), 'p')

    def parse(self):
        with open(self.inputFile, 'r') as file:
            lines = file.read().splitlines()
            # print(lines)
        
        parsedLines = []
        orderedListCounter = 0

        for line in lines:
            if self.g_orderedListPattern.match(line):
                orderedListCounter += 1
                item = self._parseLine(line, orderedListCounter)
            else:
                orderedListCounter = 0
                item = self._parseLine(line)
        
            if item is not None:
                parsedLines.append(item)
        return parsedLines