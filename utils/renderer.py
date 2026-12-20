import sys
from utils.debugger import Debugger

class Renderer:
    ansiOpen = {
        'b': '\x1b[1m',
        'i': '\x1b[3m',
        's': '\x1b[9m',
    }
    ansiClose = {
        'b': '\x1b[22m',
        'i': '\x1b[23m',
        's': '\x1b[29m',
    }
    headingColors = {
        'h1': '\x1b[1;36m',
        'h2': '\x1b[1;34m',
        'h3': '\x1b[1;32m',
        'h4': '\x1b[1;33m',
        'h5': '\x1b[1;35m',
        'h6': '\x1b[1m',
    }

    def __init__(self, parsedLines, debugMode, useAnsi=None):
        self.parsedLines = parsedLines
        self.useAnsi = sys.stdout.isatty() if useAnsi is None else useAnsi
        self.debugMode = debugMode
        self.debugger = Debugger(debugMode)

    def _color(self, code, text):
        return f'{code}{text}\x1b[0m' if self.useAnsi else text

    def _renderInline(self, tokens):
        if isinstance(tokens, str):
            return tokens

        parts = []

        for token in tokens:
            if len(token) == 3:
                payload, kind, metadata = token
            else:
                payload, kind = token
                metadata = None
            if kind == 'text':
                parts.append(payload)
            elif kind == 'code':
                parts.append(self._color('\x1b[48;5;236m\x1b[38;5;252m', payload))
            elif kind == 'link':
                innerTokens = payload
                url = metadata
                innerText = self._renderInline(innerTokens)
                linkStyle = '\x1b[4;34m'
                if self.useAnsi:
                    parts.append(f'\x1b]8;;{url}\x1b\\{linkStyle}{innerText}\x1b[0m\x1b]8;;\x1b\\')
                else:
                    # Fallback for non-ANSI environments
                    parts.append(f'{innerText} ({url})')
            elif kind in self.ansiOpen:
                inner = self._renderInline(payload)
                if self.useAnsi:
                    parts.append(f'{self.ansiOpen[kind]}{inner}{self.ansiClose[kind]}')
                else:
                    parts.append(inner)
        return ''.join(parts)

    def _renderBlock(self, entry):
        # self.debugger.print(entry)

        if len(entry) > 2: 
            payload, tag, metadata = entry
        else: 
            payload, tag = entry
            metadata = None
        
        rendered = self._renderInline(payload)
        
        if tag == 'ol':
            return f'  {metadata}. {self._renderInline(payload)}'
        if tag in self.headingColors:
            return self._color(self.headingColors[tag], rendered)
        if tag == 'ul':
            return f'  • {rendered}'
        if tag == 'quote':
            bar = self._color('\x1b[90m', '|')
            italic = self._color('\x1b[3m', rendered)
            return f'  {bar} {italic}'
        if tag == 'codeblock':
            code = payload
            lang = metadata
            lines = code.splitlines()

            if self.useAnsi:
                backgroundAndForeground = '\x1b[48;5;236m\x1b[38;5;252m'
                coloredLines = [f'{backgroundAndForeground}    {l} \x1b[K\x1b[0m' for l in lines]
                res = '\n'.join(coloredLines)
                if lang:
                    res = f'\x1b[1;38;5;252m {lang} ' + '\n' + res
                return res
            else:
                indented = '\n'.join(f'    {l}' for l in lines)
                if lang:
                    return f'[{lang}]\n{indented}'
                return indented

        return rendered

    def render(self):
        output = '\n'.join(self._renderBlock(entry) for entry in self.parsedLines)
        print(output)