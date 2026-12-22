# TTYDown
It's basically `cat` but for markdown! (Unfinished)

I use headless servers all the time and work on GitHub repos through SSH, and sometimes I need to read READMEs through the terminal, and reading unformatted markdown is honestly super annoying and cluttered in my multi-pane terminal, so I decided to make this project, it's basically the `cat` command for previewing markdown files.

## How it works:
It takes an input markdown file, parses its content recursively into an AST style list of tokens, then a renderer decodes every token into its equivalent text + ANSI code combo and then prints the entire text to the terminal

## Usage:
```
ttydown file.md
```

## Plans:
- Interactive markdown editor with preview
- Actual headings with different font sizes instead of color coding
- Remove debugger
- Image support
- Backslash escapes
- HTML tags

## Planned bug fixes:
- Fix buggy parsing when links have brackets in them

## Current limitations
- No different font sizes because of terminal emulator limitations

## AI Usage declaration
- Gemini Helium has been used to get the proper ANSI escape code sequences for terminal formatting.
- Qwen 3.7 has been used to point out bugs and edge cases I wasn't aware of during development.