import sys
import regex
from pygments import highlight
from pygments.formatters import Terminal256Formatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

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
    codeBg = '\x1b[48;5;236m'
    codeFg = '\x1b[38;5;252m'
    ansiReset = regex.compile(r'\x1b\[((?:00|0|39|49)(?:;(?:00|0|39|49))*)m')
    ansiSeq = regex.compile(r'\x1b\[[0-9;]*m')

    def __init__(self, parsedLines, debugMode, useAnsi=None):
        self.parsedLines = parsedLines
        self.useAnsi = sys.stdout.isatty() if useAnsi is None else useAnsi
        self.debugMode = debugMode
        self.codeFormatter = Terminal256Formatter(style='monokai')

    def _keepCodeStyle(self, line):
        def restore(match):
            codes = match.group(1).split(';')
            out = match.group(0)
            if any(c in ('00', '0', '49') for c in codes):
                out += self.codeBg
            if any(c in ('00', '0', '39') for c in codes):
                out += self.codeFg
            return out
        return self.ansiReset.sub(restore, line)

    def _color(self, code, text):
        return f'{code}{text}\x1b[0m' if self.useAnsi else text

    def _highlightCode(self, code, lang):
        if not lang:
            return code
        try:
            lexer = get_lexer_by_name(lang, stripnl=False, ensurenl=False)
        except ClassNotFound:
            return code
        return highlight(code, lexer, self.codeFormatter)

    def _renderInline(self, tokens):
        if isinstance(tokens, str):
            return tokens

        parts = []

        for token in tokens:
            if self.debugMode:
                print(token)
            if len(token) == 3:
                payload, kind, metadata = token
            else:
                payload, kind = token
                metadata = None
            if kind == 'text':
                parts.append(payload)
            elif kind == 'code':
                parts.append(self._color(f'{self.codeBg}{self.codeFg}', payload))
            elif kind == 'img':
                alt = payload
                url = metadata
                label = alt or url
                if self.useAnsi:
                    parts.append(f'\x1b]8;;{url}\x1b[2;35m[img: {label}]\x1b[0m\x1b]8;;\x1b\\')
                else:
                    parts.append(f'[img: {label}] ({url})')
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
            code = payload.expandtabs(4)
            lang = metadata

            if self.useAnsi:
                lines = self._highlightCode(code, lang).splitlines()
                widths = [len(self.ansiSeq.sub('', l)) for l in lines]
                maxWidth = max(widths, default=0)

                styled = [
                    f'{self.codeBg}{self.codeFg}  {self._keepCodeStyle(l)}{" " * (maxWidth - w)} \x1b[0m'
                    for l, w in zip(lines, widths)
                ]
                res = '\n'.join(styled)
                if lang:
                    res = f'{self.codeBg}{self.codeFg} {lang} \x1b[0m\n' + res
                return res

        return rendered

    def render(self):
        output = '\n'.join(self._renderBlock(entry) for entry in self.parsedLines)
        print(output)