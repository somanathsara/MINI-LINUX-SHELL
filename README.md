

## Install and run

Requires Python 3.9 or newer.

    pip install -r requirements.txt

| System  | Start it |
|---------|----------|
| Windows | double-click `MiniShell.bat` (or `python shell.py`) |
| macOS   | double-click `MiniShell.command` (first time: `chmod +x MiniShell.command`) |
| Linux   | `./MiniShell.sh` (first time: `chmod +x MiniShell.sh`), or use `MiniShell.desktop` for an app icon |

`prompt_toolkit` gives live syntax highlighting; without it the shell still works with Tab completion.

## Shell features

`&&` `||` `;` `|` `>` `>>` `<`, `$(command)`, `$((math))`, `$VAR`, `$?`, quoting and escapes,
`&` background jobs with `jobs` `fg` `bg` `kill`, `alias`, functions, `if/for/while`,
multi-line input, `source file`, Tab completion. Type `help` inside the shell for the full list.
