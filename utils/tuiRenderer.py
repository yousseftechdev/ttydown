from textual.app import App, ComposeResult
from textual.containers import VerticalScroll
from textual.markup import escape
from textual.widgets import Static


class TuiRenderer(App):
    CSS = '''
    VerticalScroll {
        padding: 1 2;
    }
    Static.h1 {
        text-style: bold;
        color: cyan;
        border-bottom: solid cyan;
        padding: 0 0 1 0;
        margin: 1 0;
    }
    Static.h2 {
        text-style: bold;
        color: dodgerblue;
        margin: 1 0 0 0;
    }
    Static.h3, Static.h4, Static.h5, Static.h6 {
        text-style: bold;
        color: ansi_green;
        margin: 1 0 0 0;
    }
    Static.ul, Static.ol {
        padding: 0 0 0 2;
    }
    Static.quote {
        border-left: tall grey;
        padding: 0 0 0 2;
        color: #414141;
    }
    Static.p {
        margin: 0 0 1 0;
    }
    '''

    markupOpen = {
        'b': '[b]',
        'i': '[i]',
        's': '[s]',
        'code': '[reverse]',
    }
    markupClose = {
        'b': '[/b]',
        'i': '[/i]',
        's': '[/s]',
        'code': '[/reverse]',
    }

    BINDINGS = [
        ('q', 'Quit', 'Quit the app')
    ]

    def __init__(self, parsedLines):
        super().__init__()
        self.parsedLines = parsedLines

    def _toMarkup(self, tokens) -> str:
        parts = []
        for payload, kind in tokens:
            if kind == 'text':
                parts.append(escape(payload))
            elif kind == 'code':
                parts.append(f'[reverse]{escape(payload)}[/reverse]')
            elif kind in self.markupOpen:
                inner = self._toMarkup(payload)
                parts.append(f'{self.markupOpen[kind]}{inner}{self.markupClose[kind]}')
        return ''.join(parts)

    def compose(self) -> ComposeResult:
        with VerticalScroll():
            for entry in self.parsedLines:
                if entry[1] == 'ol':
                    tokens, _, number = entry
                    yield Static(f'{number}. {self._toMarkup(tokens)}', classes='ol')
                    continue

                tokens, tag = entry
                text = self._toMarkup(tokens)

                if tag == 'ul':
                    yield Static(f'• {text}', classes='ul')
                else:
                    yield Static(text, classes=tag)

    def action_quit(self):
        exit(0)

    def render(self):
        self.run()