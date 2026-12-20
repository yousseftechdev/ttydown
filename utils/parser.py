import re
from utils.debugger import Debugger # type: ignore

class Parser:
    headingPrefixes = ('#', '##', '###', '####', '#####', '######')
    listPrefixes = ('-', '*')
    orderedListPattern = re.compile(r'^(\d+)\.\s+(.*)$')
    formatRegexPattern = re.compile(r'(\[[^\]]+\]\([^)]+\)|\*\*.*?\*\*|_[^_]+_|~~.*?~~|`[^`]+`)')

    def __init__(self, inputFile, debugMode):
        self.inputFile = inputFile
        self.debugMode = debugMode
        self.debugger = Debugger(debugMode)
        # self.debugger.print(self.formatRegexPattern.split("_**regex debug message**_"))

    # Parses recursively for nested inline formatting
    def _parseInline(self, text):
        tokens = []
        for part in self.formatRegexPattern.split(text):
            if not part:
                continue
            # Links
            if part.startswith('[') and '](' in part and part.endswith(')'):
                idx = part.index('](')
                linkText = part[1:idx]
                linkUrl = part[idx+2:-1]
                tokens.append((self._parseInline(linkText), 'link', linkUrl))
                continue
            # Bold
            if part.startswith('**') and part.endswith('**') and len(part) > 4:
                tokens.append((self._parseInline(part[2:-2]), "b"))
            # Italic
            elif part.startswith('_') and part.endswith('_') and len(part) > 2:
                tokens.append((self._parseInline(part[1:-1]), "i"))
            # Strike through
            elif part.startswith('~~') and part.endswith('~~') and len(part) > 4:
                tokens.append((self._parseInline(part[2:-2]), "s"))
            # Code
            elif part.startswith('`') and part.endswith('`') and len(part) > 2:
                tokens.append((part[1:-1], "code"))
            # Unformatted
            else:
                tokens.append((part, "text"))

        # self.debugger.print(tokens)
        return tuple(tokens)

    # Parses each line seperately
    def _parseLine(self, line, orderedListCounter=0):
        stripped = line.strip()
        if not stripped:
            return None

        # Match and check if line is part of an ordered list
        orderedListMatch = self.orderedListPattern.match(line)
        if orderedListMatch:
            rest = orderedListMatch.group(2)
            return (self._parseInline(rest), 'ol', orderedListCounter)

        parts = line.split(" ", 1)
        prefix, rest = parts[0], (parts[1] if len(parts) > 1 else "")

        if prefix in self.headingPrefixes and rest:
            return (self._parseInline(rest), f'h{len(prefix)}')
        if prefix in self.listPrefixes and rest:
            return (self._parseInline(rest), 'ul')
        if prefix == '>' and rest:
            return (self._parseInline(rest), 'quote')

        return (self._parseInline(line), 'p')

    # Creates the final tokens list after parsing is done and keeps track of multi-line blocks (ordered lists, code blocks, etc.)
    def parse(self):
        with open(self.inputFile, 'r') as file:
            lines = file.read().splitlines()
            # self.debugger.print(lines)
        
        parsedLines = []
        orderedListCounter = 0

        inCodeBlock = False
        codeBlockLines = []
        codeBlockLang = ''

        for line in lines:
            if line.startswith('```'):
                if not inCodeBlock:
                    inCodeBlock = True
                    codeBlockLang = line[3:].strip()
                    codeBlockLines = []
                else:
                    inCodeBlock = False
                    # Append the accumilated text as a single tuple
                    parsedLines.append(('\n'.join(codeBlockLines), 'codeblock', codeBlockLang))
                    # self.debugger.print(codeBlockLang)
                continue

            if inCodeBlock:
                codeBlockLines.append(line)
                continue

            if self.orderedListPattern.match(line):
                orderedListCounter += 1
                item = self._parseLine(line, orderedListCounter)
            else:
                orderedListCounter = 0
                item = self._parseLine(line)
        
            if item is not None:
                parsedLines.append(item)
        if inCodeBlock:
            parsedLines.append(('\n'.join(codeBlockLines), 'codeblock', codeBlockLang))

        # for line in parsedLines:
        #     self.debugger.print(line)
        return parsedLines