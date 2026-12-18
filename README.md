# TTYDown
It's basically `cat` but for markdown!

I use headless servers all the time and work on GitHub repos through SSH, and sometimes I need to read READMEs through the terminal, and reading unformatted markdown is honestly super annoying and cluttered in my multi-pane terminal, so I decided to make this project, it's basically the `cat` command for previewing markdown files.

## How it works:
It takes an input markdown file, parses its content recursively into an AST style list of tokens, then a renderer decodes every token into its equivalent text + ANSI code combo and then prints the entire text to the terminal

## Usage:
```
ttydown file.md
```

## Planned features:
- Code blocks
- Syntax highlighting for code blocks
- Interactive markdown editor with preview
- Hyperlinks
- Actual headings with different font sizes instead of color coding

## Current limitations
- No different font sizes because of terminal emulator limitations
- No clickable links because of terminal emulator limitations