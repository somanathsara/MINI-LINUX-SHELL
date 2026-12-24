import os, sys, commands
from colorama import Fore, init, Back

if getattr(sys, "frozen", False):
    SHELL_DIR = os.path.dirname(sys.executable)
else:
    SHELL_DIR = os.path.dirname(os.path.abspath(__file__))

history_path = os.path.join(SHELL_DIR, "history.txt")
help_path = os.path.join(SHELL_DIR, "help.txt")


def grep_redirection(command):
    part = command.split(">")
    left = part[0].strip()
    right = part[1].strip()
    data = commands.grep(left)
    for line in data:
        with open(right, "a") as file:
            file.write(line)


def grep_pipe(args, data):
    found = False
    word = args[0]
    required_line = []
    for line in data:
        if word in line:
            required_line.append(line)
            found = True
    if not found:
        print("No match found!")
    return required_line


def cat_pipe(args, data):
    datas = []
    try:
        for file in args:
            with open(file, "r") as f:
                content = f.readlines()
            datas.extend(content)
    except FileNotFoundError:
        print("File doesn't exist")
    except IsADirectoryError:
        print("It is a directory not a file.")
    except PermissionError:
        print("Access denied to this file")
    except UnicodeDecodeError:
        print("Can not display this file, It is not a text file.")
    return datas


def head_pipe(args, data):
    req_data = data[:10]
    return req_data


def tail_pipe(args, data):
    req_data = data[-10:]
    return req_data


def wc_pipe(args, data):
    print(len(data))


def sort_pipe(args, data):
    # sort [-r reverse] [-n numeric] [-u unique] [-f ignore case] [-k N column] [file ...]
    flags = set()
    column = None
    files = []
    i = 0
    while i < len(args):
        a = args[i]
        if a == "-k" and i + 1 < len(args):
            column = int(args[i + 1])
            i += 1
        elif a.startswith("-") and len(a) > 1:
            flags.update(a[1:])
        else:
            files.append(a)
        i += 1
    lines = []
    if files:
        for file in files:
            try:
                with open(file, "r") as f:
                    lines.extend(f.readlines())
            except FileNotFoundError:
                print(f"sort: {file}: No such file or directory")
    else:
        lines = list(data or [])
    lines = [l.rstrip("\n") for l in lines]
    if "u" in flags:
        lines = list(dict.fromkeys(lines))

    def key(line):
        text = line
        if column is not None:
            parts = line.split()
            text = parts[column - 1] if 0 < column <= len(parts) else ""
        if "n" in flags:
            digits = ""
            for ch in text.strip():
                if ch.isdigit() or (ch in "-." and ch not in digits):
                    digits += ch
                else:
                    break
            try:
                return (float(digits), line)
            except ValueError:
                return (0.0, line)
        return text.lower() if "f" in flags else text

    lines.sort(key=key, reverse="r" in flags)
    return [l + "\n" for l in lines]


def uniq_pipe(args, data):
    """uniq [-c count] [-d only repeated] [-u only unique] [-i ignore case] [file]
    Like real uniq, it only merges lines that are next to each other (use sort first).
    """
    flags = set()
    files = []
    for a in args:
        if a.startswith("-") and len(a) > 1:
            flags.update(a[1:])
        else:
            files.append(a)
    lines = []
    if files:
        for file in files:
            try:
                with open(file, "r") as f:
                    lines.extend(f.readlines())
            except FileNotFoundError:
                print(f"uniq: {file}: No such file or directory")
    else:
        lines = list(data or [])
    lines = [l.rstrip("\n") for l in lines]
    groups = []  # [text, how many times in a row]
    for line in lines:
        if groups and (
            groups[-1][0].lower() == line.lower()
            if "i" in flags
            else groups[-1][0] == line
        ):
            groups[-1][1] += 1
        else:
            groups.append([line, 1])
    result = []
    for text, count in groups:
        if "d" in flags and count < 2:
            continue
        if "u" in flags and count > 1:
            continue
        result.append(f"{count:>4} {text}\n" if "c" in flags else text + "\n")
    return result


def color(command):
    colors = {
        "red": Fore.RED,
        "green": Fore.GREEN,
        "blue": Fore.BLUE,
        "yellow": Fore.YELLOW,
        "white": Fore.WHITE,
        "reset": Fore.RESET,
        "cyan": Fore.CYAN,
        "magneta": Fore.MAGENTA,
    }
    part = command.split()
    if part[1] in colors:
        cureent_color = colors[part[1]]
    else:
        print("Invalid color!")
    return cureent_color
