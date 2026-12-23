import regex
from utils.debugger import Debugger # type: ignore

class Parser:
    headingPrefixes = ('#', '##', '###', '####', '#####', '######')
    listPrefixes = ('-', '*')
    orderedListPattern = regex.compile(r'^(\d+)\.\s+(.*)$')
    formatRegexPattern = regex.compile(
        r'\[[^\]]+\]\((?:[^()]|(?P<p>\((?:[^()]|(?&p))*\)))+\)'
        r'|\*\*.*?\*\*'
        r'|_[^_]+_'
        r'|~~.*?~~'
        r'|`[^`]+`'
    )

    def __init__(self, inputFile, debugMode):
        self.inputFile = inputFile
        self.debugMode = debugMode
        self.debugger = Debugger(debugMode)
        # self.debugger.print(self.formatRegexPattern.split("_**regex debug message**_"))

    # Parses recursively for nested inline formatting
    def _parseInline(self, text):
        tokens = []
        last = 0
        for match in self.formatRegexPattern.finditer(text):
            if match.start() > last:
                tokens.append((text[last:match.start()], 'text'))
            
            part = match.group(0)
            
            # Links
            if part.startswith('[') and '](' in part and part.endswith(')'):
                idx = part.index('](')
                linkText = part[1:idx]
                linkUrl = part[idx+2:-1]
                self.debugger.print((self._parseInline(linkText), 'link', linkUrl))
                tokens.append((self._parseInline(linkText), 'link', linkUrl))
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

            last = match.end()

        # self.debugger.print(tokens)
        if last < len(text):
            tokens.append((text[last:], 'text'))
        
        return tuple(tokens)

    # Parses each line seperately
    def _parseLine(self, line, orderedListCounter=0):
        parts = line.split(" ", 1)
        prefix, rest = parts[0], (parts[1] if len(parts) > 1 else "")

        # Ordered lists
        orderedListMatch = self.orderedListPattern.match(line)
        if orderedListMatch:
            rest = orderedListMatch.group(2)
            return (self._parseInline(rest), 'ol', orderedListCounter)
        # Headings
        if prefix in self.headingPrefixes and rest:
            return (self._parseInline(rest), f'h{len(prefix)}')
        # Unordered lists
        if prefix in self.listPrefixes and rest:
            return (self._parseInline(rest), 'ul')
        # Quotes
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