# MiniShell: a Linux-style shell written in Python

MiniShell is a command-line shell built from scratch in Python. It runs on **Windows, macOS and Linux**.
It is more than a list of commands: it has its own tokenizer, parser and executor, so it understands
chaining, pipes, quoting, variables, functions and loops the way a real shell does.

Created by **Er. Somanath Sara**. Started in the 2nd year of B.Tech and later rebuilt with a proper
parsing engine.

```
/home/you/project/MiniShell:> greet() { echo "Hello, $1!"; }
/home/you/project/MiniShell:> for n in Ada Linus; do greet $n; done
Hello, Ada!
Hello, Linus!
/home/you/project/MiniShell:> cat log.txt | grep -i error | sort | uniq -c && echo "done"
```

## Features

| Feature | Example |
|---|---|
| Command chaining | `make && echo ok`, `cmd1 \|\| cmd2`, `a ; b` |
| Exit status | `false; echo $?` prints `1` |
| Command substitution | `echo $(pwd)`, nested `$(echo $(date))` |
| Arithmetic | `echo $((2 + 3 * 4))` |
| Variables | `$HOME`, `$USER`, `$PATH`, `${NAME}`, `NAME=Ada`, `export` |
| Quoting and escapes | `'literal $x'`, `"expanded $x"`, `a\ b` |
| Pipes and redirects | `\|`, `>`, `>>`, `<` |
| Background jobs | `python app.py &`, `jobs`, `fg`, `bg`, `kill %1` |
| Multi-line input | open quotes, `\` at end of line, `if`, `for`, `while`, `{ }` |
| Aliases | `alias ll="ls -la"`, `unalias ll` |
| Functions | `name() { ...; }`, `$1 $2 $# $@`, `return N` |
| Control flow | `if/elif/else`, `for`, `while`, `until`, `break`, `continue` |
| Conditions | `[ -f file ]`, `test`, `-eq -ne -lt -gt -le -ge`, `=`, `!=` |
| Scripts | `source file.msh args` |
| Tab completion | commands, file paths, `$variables` |
| Syntax highlighting | live colours (needs `prompt_toolkit`) |
| Safe errors | errors go to stderr, so they never leak into pipes or files |

## Install and run

Requires **Python 3.9 or newer**.

```
pip install -r requirements.txt
```

| System | Start it |
|---|---|
| Windows | double-click `MiniShell.bat` (or run `python shell.py`) |
| macOS | double-click `MiniShell.command` (first time: `chmod +x MiniShell.command`) |
| Linux | `./MiniShell.sh` (first time: `chmod +x MiniShell.sh`), or edit and use `MiniShell.desktop` for an app icon |

`prompt_toolkit` adds live syntax highlighting. Without it the shell still works, with Tab completion only.

## Built-in commands and options

| Command | Options |
|---|---|
| `ls` | `-a` hidden, `-l` long, `-h` human sizes, `-R` recursive, `-t` by time, `-r` reverse, `-d` |
| `cd` | `cd -` (previous folder), `cd ~`, quoted paths |
| `cat` | `-n` number lines, several files |
| `head` / `tail` | `-n N`, `-N`, `-q`, several files |
| `grep` | `-i` `-v` `-c` `-n` `-l` `-w` `-r` `-F` `-e`, `-h`, regular expressions |
| `wc` | `-l` `-w` `-c`, several files with a total |
| `sort` | `-r` `-n` `-u` `-f` `-k N` |
| `uniq` | `-c` `-d` `-u` `-i` |
| `mkdir` | `-p` parents, `-v` |
| `touch` | `-c` (do not create) |
| `cp` | `-r` `-i` `-n` `-v` |
| `mv` | `-i` `-n` `-v`, rename or move many files |
| `rm` | `-r` `-f` `-i` `-v`, refuses to delete `.`, `..`, the drive root and your home folder |
| `tree` | `-a` `-d` `-L depth` |
| `find` | `-name` `-iname` `-type f\|d` `-maxdepth N`, or `find NAME [folder]` |
| `history` | `history N`, `history -c` |
| `echo` | `-n`, `-e` |
| `alias`, `unalias`, `export`, `source`, `jobs`, `fg`, `bg`, `kill`, `sleep`, `true`, `false`, `test`, `[` | |

Anything that is not built in (for example `python`, `git`, `node`) runs as a normal program.
Type `help` inside the shell for a short summary.

## Project structure

```
MINI-LINUX-SHELL/
|-- shell.py            main loop: reads a line, hands it to the engine
|-- commands.py         commands + the engine (tokenizer, parser, executor, jobs, completion)
|-- utils.py            colour helper for the prompt
|-- help.txt            text shown by the help command
|-- history.txt         saved command history
|-- requirements.txt    colorama, prompt_toolkit, pyreadline3 (Windows)
|-- MiniShell.bat       Windows launcher
|-- MiniShell.command   macOS launcher
|-- MiniShell.sh        Linux launcher
|-- MiniShell.desktop   optional Linux app icon
|__ README.md
```

### How a line is processed

```
text -> tokenizer -> parser -> executor
        quotes,      builds a   runs && || | ; &, expands $vars,
        escapes,     syntax     $(...) and wildcards, calls the
        $( )         tree       command, records the exit status
```

## Limitations

- No `Ctrl+Z` stop, `2>&1`, backticks or the `local` keyword.
- Some older commands (`set`, `env`, `unset`) use a simple `.env` file instead of real environment variables.
- On Windows, `bg` cannot resume a stopped job.

## Roadmap

- Ideas: `2>&1`, `local` variables, command history search, a `chmod` command, and packaging for `pip install`.
- Exit: `Ctrl + D`, No `Ctrl + C` Kill Terminal

## Author

Somanath Sara: [github.com/somanathsara](https://github.com/somanathsara)
