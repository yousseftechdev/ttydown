import sys


class Renderer:
    g_ansiOpen = {
        'b': '\x1b[1m',
        'i': '\x1b[3m',
        's': '\x1b[9m',
    }
    g_ansiClose = {
        'b': '\x1b[22m',
        'i': '\x1b[23m',
        's': '\x1b[29m',
    }
    g_headingColors = {
        'h1': '\x1b[1;36m',
        'h2': '\x1b[1;34m',
        'h3': '\x1b[1;32m',
        'h4': '\x1b[1;33m',
        'h5': '\x1b[1;35m',
        'h6': '\x1b[1m',
    }

    def __init__(self, parsedLines, useAnsi=None):
        self.parsedLines = parsedLines
        self.useAnsi = sys.stdout.isatty() if useAnsi is None else useAnsi

    def _color(self, code, text):
        return f'{code}{text}\x1b[0m' if self.useAnsi else text

    def _renderInline(self, tokens):
        parts = []
        for payload, kind in tokens:
            if kind == 'text':
                parts.append(payload)
            elif kind == 'code':
                parts.append(self._color('\x1b[48;5;236m\x1b[38;5;252m', payload))
            elif kind in self.g_ansiOpen:
                inner = self._renderInline(payload)
                if self.useAnsi:
                    parts.append(f'{self.g_ansiOpen[kind]}{inner}{self.g_ansiClose[kind]}')
                else:
                    parts.append(inner)
        return ''.join(parts)

    def _renderBlock(self, entry):
        if entry[1] == 'ol':
            tokens, _, number = entry
            return f'  {number}. {self._renderInline(tokens)}'

        tokens, tag = entry
        rendered = self._renderInline(tokens)

        if tag in self.g_headingColors:
            return self._color(self.g_headingColors[tag], rendered)
        if tag == 'ul':
            return f'  • {rendered}'
        if tag == 'quote':
            bar = self._color('\x1b[90m', '|')
            italic = self._color('\x1b[3m', rendered)
            return f'  {bar} {italic}'
        return rendered

    def render(self):
        output = '\n'.join(self._renderBlock(entry) for entry in self.parsedLines)
        print(output)