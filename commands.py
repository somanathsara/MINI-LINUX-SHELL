import os, sys
import shutil, glob
import re, io, ast, time, signal, getpass, datetime
import subprocess, threading, contextlib, fnmatch

SHELL_DIR = os.path.dirname(os.path.abspath(__file__))
history_path = os.path.join(SHELL_DIR, "history.txt")
help_path = os.path.join(SHELL_DIR, "help.txt")

cmd_list = []


def help(command):
    with open(help_path, "r") as f:
        data = f.read()
    print(data)


def clear(command):
    os.system("cls" if os.name == "nt" else "clear")


def exit(command):
    print("Exit from Minishell!")
    sys.exit()


def history(command):
    for i, cmd in enumerate(cmd_list, start=1):
        print(f"{i}.{cmd}")


def pwd(command):
    print(os.getcwd())


def mkdir(command):
    if command == "mkdir":
        print("Missing folder operand!")
    else:
        folder = command[6:]
        if os.path.exists(folder):
            print("Directory already exist. ")
        else:
            os.mkdir(folder)


def rmdir(command):
    if command == "rmdir":
        print("Missing folder operand")
    else:
        folder = command[6:]
        try:
            os.rmdir(folder)
            print("Directory removed Successfully.")
        except FileNotFoundError:
            print("Directory doesn't exist")
        except OSError:
            print("Directory is not empty. ")


def cd(command):
    part = command.split(maxsplit=1)
    if len(part) > 1:
        change_directory(part[1])
    else:
        home = os.path.expanduser("~")
        os.chdir(home)


def ls(command):
    part = command.split()
    if len(part) == 1:
        folders = os.listdir()
        for i in folders:
            print(i)
    else:
        files = part[1:]
        for file in files:
            print(file)


def touch(command):
    folder = command[6:]
    try:
        file = open(folder, "a")
        file.close()
    except FileExistsError:
        print("File Already exist")
    except PermissionError:
        print("Permission denied")


def Remove(command):  # protected
    part = command.split()
    file_name = part[1:]
    try:
        if len(file_name) > 10:
            choice = input(
                f"Do you really want to delete {len(file_name)} files ?(y/n)"
            )
            if choice == "y":
                rm(file_name)
        else:
            rm(file_name)
    except PermissionError:
        print("Permission Denied!")
    except FileNotFoundError:
        print("File doesn't exist")


def rm(file_name):
    for file in file_name:
        if os.path.isdir(file):
            print("It's a directory not a file.")
        elif os.path.isfile(file):
            os.remove(file)
            print("File deleted succesfully. ")
        else:
            print("File not found")


def cat(command):
    try:
        part = command.split()
        file_names = part[1:]
        for file in file_names:
            with open(file, "r") as file:
                data = file.read()
            print(data)
    except FileNotFoundError:
        print("File doesn't exist")
    except IsADirectoryError:
        print("It is a directory not a file.")
    except PermissionError:
        print("Access denied to this file")
    except UnicodeDecodeError:
        print("Can not display this file, It is not a text file.")


def echo(command):
    try:
        if ">>" in command:
            left, right = command.split(">>")
            data = left[5:]
            file = right.strip()
            with open(file, "a") as file:
                file.write(data + "\n")
        elif ">" in command:
            left, right = command.split(">")
            data = left[5:].strip()
            filename = right.strip()
            with open(filename, "w") as file:
                file.write(data)
        else:
            data = command[5:]
            print(f"{data}")
    except FileExistsError:
        print("File Already exist.")


def move(command):
    try:
        part = command.split()
        destination = part[-1]
        if os.path.isdir(destination):
            files = part[1:-1]
            for source in files:
                new_destination = os.path.join(destination, os.path.basename(source))
                os.rename(source, new_destination)
    except FileNotFoundError:
        print("File not found.")
    except PermissionError:
        print("Access denied to move the file!")
    except FileExistsError:
        print("File already exist in the directory.")
    except OSError:
        print("Invalid destination path.")


def copy(command):
    try:
        part = command.split()
        counter = len(part)
        files = part[1:-1]
        destination = part[-1]
        if os.path.isdir(destination):
            for source in files:
                dest_path = os.path.join(destination, os.path.basename(source))
                shutil.copy(source, dest_path)
        else:
            print("No folder exist")
    except FileNotFoundError:
        print("File not found.")
    except PermissionError:
        print("Access denied to copy this file.")
    except IsADirectoryError:
        print("Choosen item is a directory. ")
    except shutil.SameFileError:
        print("Source & destination are the same file.")
    except OSError:
        print("Invalid path.")


def tree(path=".", prefix=""):
    if prefix == "":
        parts = path.split()
        path = parts[1] if len(parts) > 1 else "."
    data = os.listdir(path)
    for index, i in enumerate(data, start=0):
        full_path = os.path.join(path, i)
        if len(data) - 1 == index:
            new_prefix = prefix + "        "
        else:
            new_prefix = prefix + "|       "
        if len(data) - 1 == index:
            connector = "|_____"
        else:
            connector = "|-----"
        if i.startswith("."):
            continue
        print(prefix + connector + i)
        if os.path.isdir(full_path):
            tree(full_path, new_prefix)


def change_directory(command):
    try:
        if command == "~":
            home = os.path.expanduser("~")
            os.chdir(home)
            return
        os.chdir(command)
    except FileNotFoundError:
        print("No Directory avalaible")
    except NotADirectoryError:
        print("Path is a file, not a directory.")


def find(command):
    part = command.split()
    if len(part) < 2:
        print("Missing file operand!")
        return
    target = part[1]
    start = (
        part[2] if len(part) > 2 else "."
    )  # find NAME [FOLDER]  (default: current folder)
    try:
        found = False
        for root, dirs, files in os.walk(start):
            for i in files:
                if i == target:
                    print(os.path.join(root, i))
                    found = True
            for d in dirs:
                if d == target:
                    print(os.path.join(root, d))
                    found = True
        if not found:
            print("File not found")
    except PermissionError:
        print("Access denied to see this files.")


def insensitive_grep(word, file_names):
    for file in file_names:
        with open(file, "r") as file:
            data = file.readlines()
        for line in data:
            if word.lower() in line.lower():
                print(line, end="")
        print("\n")


def count_grep(word, file_names):
    for file in file_names:
        count_num = 0
        with open(file, "r") as file:
            data = file.readlines()
        for line in data:
            show = line.count(word)
            count_num += show
        print(count_num)


def linenum_grep(word, file_names):
    found = False
    for file in file_names:
        with open(file, "r") as file:
            data = file.readlines()
        for index, line in enumerate(data, start=1):
            if word in line:
                found = True
                print(f"{index} . {line}", end="")
    print("\n")
    if not found:
        print("No line found contain this word.")


def grep(command):
    part = command.split()
    cmd = part[0]
    other = part[1:]
    try:
        found = False
        if other[0] in ["-c", "-n", "-i"]:
            new_part = other
            option_flag = new_part[0]
            word = new_part[1]
            file = new_part[2:]
            if option_flag == "-i":
                insensitive_grep(word, file)
            elif option_flag == "-c":
                count_grep(word, file)
            elif option_flag == "-n":
                linenum_grep(word, file)
        else:
            output = []
            new_part = other
            word = new_part[0]
            file_names = new_part[1:]
            for file in file_names:
                with open(file, "r") as f:
                    data = f.readlines()
                for line in data:
                    if word in line:
                        found = True
                        output.append(line)
                print("\n")
            if not found:
                print("No match file found.")
    except FileNotFoundError:
        print("File not found")
    return output


def head(command):
    try:
        part = command.split()
        file = part[1]
        with open(file, "r") as file:
            data = file.readlines()
            if len(data) > 10:
                for i in range(10):
                    print(data[i], end="")
            else:
                for line in data:
                    print(line, end="")
        print("\n")
    except FileNotFoundError:
        print("File not found")
    except IsADirectoryError:
        print("It's a directory.")
    except PermissionError:
        print("Access denied to this file.")


def tail(command):
    try:
        part = command.split()
        file = part[1]
        with open(file, "r") as file:
            data = file.readlines()
        if len(data) > 10:
            require_data = data[-10:]
            for line in require_data:
                print(line, end="")
        else:
            for line in data:
                print(line, end="")
        print("\n")
    except FileNotFoundError:
        print("File doesn't Exist")
    except PermissionError:
        print("Access denied to this file.")
    except IsADirectoryError:
        print("It's a directory.")


def wc(command):
    part = command.split()
    cmd = part[0]
    file = part[1]
    try:
        with open(file, "r") as f:
            data = f.readlines()
        count_line = len(data)
        count_word = 0
        count_character = 0
        for line in data:
            words = line.split()
            count_word += len(words)
            for char in words:
                count_character += len(char)
        print(f"{count_line} {count_word} {count_character} {file}")
    except FileNotFoundError:
        print("File doesn't exist.")
    except IsADirectoryError:
        print("It's a directory.")
    except PermissionError:
        print("Access Denied to this file!")


def sorting(command):
    part = command.split()
    cmd = part[0]
    file_name = part[1]
    try:
        with open(file_name, "r") as file:
            data = file.readlines()
        sorted_data = sorted(data)
        for line in sorted_data:
            print(line, end="")
        print("\n")
    except FileNotFoundError:
        print("File doesn't exist.")
    except IsADirectoryError:
        print("It's a directory")
    except PermissionError:
        print("Access denied to this file!")


def display_data(data):
    for line in data:
        print(line, end="")
    print("\n")


def execute_command(command):
    part = command.split()
    new_part = []
    for item in part:  # wildcart
        if "*" in item or "?" in item or "[" in item:
            match = glob.glob(item)
            new_part.extend(match)
        else:
            new_part.append(item)
    part = new_part
    command = " ".join(part)
    return command


def load_env(command):
    data = []
    if os.path.isfile(".env"):
        with open(".env", "r") as f:
            lines = f.readlines()
        env = {}
        for line in lines:
            line = line.strip()
            data.append(line)
            key, value = line.split("=", 1)
            env[key] = value
        return env
    else:
        print("No .env file exist")


def env(command):
    data = load_env(command)
    for key, value in data.items():
        print(f"{key}={value}")


def set(command):
    part = command.split("=")
    cmd = part[0].split()
    key = cmd[1].strip()
    value = part[1].strip()
    with open(".env", "a") as file:
        file.write(f"{key}={value}\n")


def unset(command):
    part = command.split()
    cmd = part[0]
    key = part[1].strip()
    env_file = load_env(command)
    # for data in env_file:
    #     if key == data.strip():
    if key in env_file:
        env_file.pop(key)
    else:
        print("No key available!")
    with open(".env", "w") as file:
        for key, value in env_file.items():
            file.write(f"{key} = {value}\n")


# =====================================================================
#  MINISHELL V2 ENGINE
#  Tokenizer -> parser -> executor.  Everything below is new; the
#  commands above are untouched and are called through run_legacy().
#
#  NOTE: this file defines set(), exit(), help(), find(), copy(), env()
#  above, which shadow the Python built-ins.  The code below therefore
#  never calls set() - it uses dict/list instead.
# =====================================================================
_REAL_STDOUT = sys.stdout


def _err(message):
    """Error messages go to stderr, so pipes, $(...) and > redirects never capture them."""
    print(message, file=sys.stderr)


KEYWORDS = (
    "if",
    "then",
    "elif",
    "else",
    "fi",
    "for",
    "in",
    "do",
    "done",
    "while",
    "until",
    "function",
    "{",
    "}",
)
_OPS = ("&&", "||", ">>", ";", "|", "&", ">", "<")


class _Signal(Exception):
    """Control flow (return / break / continue) - never an error."""


class _Return(_Signal):
    def __init__(self, code):
        self.code = code


class _Break(_Signal):
    pass


class _Continue(_Signal):
    pass


class Incomplete(Exception):
    """The input ends in the middle of a construct (open quote, 'if' without 'fi', ...)."""


class ShellSyntaxError(Exception):
    pass


class _AliasScript(Exception):
    def __init__(self, code):
        self.code = code


class _State:
    def __init__(self):
        self.status = 0  # $?
        self.vars = {}  # shell variables
        self.aliases = {}
        self.functions = {}  # name -> AST body
        self.frames = []  # positional args of running functions
        self.jobs = {}  # id -> _Job
        self.next_job = 1
        self.last_bg_pid = None  # $!
        self.legacy = {}  # the old command palette from shell.py
        self.oldpwd = None
        self.subst = None  # status of last $(...) (for  X=$(cmd); echo $?)


STATE = _State()


def register_legacy(palette):
    """shell.py hands over its old {name: function(command_string)} table."""
    STATE.legacy = palette


# ---------------------------------------------------------------------
#  1. TOKENIZER  (quoting, escapes, $(...), operators, comments)
#
#  A word is a list of segments (text, mode):
#     "n" = unquoted   -> $vars expanded, globbed, ~ expanded
#     "d" = "double"   -> $vars expanded, never globbed
#     "s" = 'single' or backslash-escaped -> completely literal
# ---------------------------------------------------------------------
def _match_paren(text, i):
    """i = index just after '$('.  Returns the index of the matching ')'."""
    depth, n = 1, len(text)
    while i < n:
        c = text[i]
        if c == "\\":
            i += 2
            continue
        if c == "'":
            j = text.find("'", i + 1)
            if j < 0:
                raise Incomplete()
            i = j + 1
            continue
        if c == '"':
            i += 1
            while i < n and text[i] != '"':
                i += 2 if text[i] == "\\" else 1
            i += 1
            continue
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise Incomplete()


def tokenize(text):
    tokens, segs, plain = [], [], []
    state = {"in_word": False}
    i, n = 0, len(text)

    def flush():
        if plain:
            segs.append(("".join(plain), "n"))
            plain.clear()

    def end_word():
        flush()
        if state["in_word"]:
            tokens.append(("word", list(segs)))
            segs.clear()
            state["in_word"] = False

    while i < n:
        c = text[i]
        if c in " \t\r":
            end_word()
            i += 1
        elif c == "\n":
            end_word()
            tokens.append(("op", ";"))
            i += 1
        elif c == "#" and not state["in_word"]:
            while i < n and text[i] != "\n":
                i += 1
        elif c == "\\":
            if i + 1 >= n:
                raise Incomplete()
            if text[i + 1] == "\n":  # line continuation
                i += 2
                continue
            flush()
            segs.append((text[i + 1], "s"))
            state["in_word"] = True
            i += 2
        elif c == "'":
            j = text.find("'", i + 1)
            if j < 0:
                raise Incomplete()
            flush()
            segs.append((text[i + 1 : j], "s"))
            state["in_word"] = True
            i = j + 1
        elif c == '"':
            flush()
            state["in_word"] = True
            i += 1
            buf = []
            while True:
                if i >= n:
                    raise Incomplete()
                ch = text[i]
                if ch == '"':
                    break
                if ch == "\\" and i + 1 < n and text[i + 1] in '"\\$`\n':
                    if text[i + 1] != "\n":
                        segs.append(("".join(buf), "d"))
                        buf = []
                        segs.append((text[i + 1], "s"))
                    i += 2
                elif ch == "$" and text[i + 1 : i + 2] == "(":
                    j = _match_paren(text, i + 2)
                    buf.append(text[i : j + 1])
                    i = j + 1
                else:
                    buf.append(ch)
                    i += 1
            segs.append(("".join(buf), "d"))
            i += 1
        elif c == "$" and text[i + 1 : i + 2] == "(":
            j = _match_paren(text, i + 2)
            plain.append(text[i : j + 1])
            state["in_word"] = True
            i = j + 1
        elif c in "&|;<>":
            for op in _OPS:
                if text.startswith(op, i):
                    end_word()
                    tokens.append(("op", op))
                    i += len(op)
                    break
        else:
            plain.append(c)
            state["in_word"] = True
            i += 1
    end_word()
    return tokens


# ---------------------------------------------------------------------
#  2. EXPANSION  ($VAR, ${VAR}, $?, $(cmd), $((1+2)), ~, wildcards)
# ---------------------------------------------------------------------
_VAR_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def get_var(name):
    frame = STATE.frames[-1] if STATE.frames else []
    if name == "?":
        return str(STATE.status)
    if name == "$":
        return str(os.getpid())
    if name == "!":
        return str(STATE.last_bg_pid or "")
    if name == "#":
        return str(len(frame))
    if name in ("@", "*"):
        return " ".join(frame)
    if name.isdigit():
        k = int(name)
        if k == 0:
            return "minishell"
        return frame[k - 1] if k <= len(frame) else ""
    if name in STATE.vars:
        return STATE.vars[name]
    if name in os.environ:
        return os.environ[name]
    if name == "HOME":
        return os.path.expanduser("~")
    if name == "USER":
        return os.environ.get("USERNAME") or getpass.getuser()
    return ""


def _to_int(text):
    try:
        return int(text)
    except ValueError:
        return 0


def _int_div(a, b):
    if b == 0:
        raise ZeroDivisionError("division by 0")
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b >= 0) else -q


def _arith(expr):
    """$((...)) - integers with + - * / % and parentheses (no eval())."""
    expr = expand_vars(expr)
    expr = _VAR_NAME.sub(lambda m: str(_to_int(get_var(m.group()))), expr)
    tree = ast.parse(expr.strip() or "0", mode="eval")

    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, int):
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            v = ev(node.operand)
            return -v if isinstance(node.op, ast.USub) else v
        if isinstance(node, ast.BinOp):
            a, b = ev(node.left), ev(node.right)
            if isinstance(node.op, ast.Add):
                return a + b
            if isinstance(node.op, ast.Sub):
                return a - b
            if isinstance(node.op, ast.Mult):
                return a * b
            if isinstance(node.op, (ast.Div, ast.FloorDiv)):
                return _int_div(a, b)
            if isinstance(node.op, ast.Mod):
                return a - b * _int_div(a, b)
        raise ShellSyntaxError("bad arithmetic expression: " + expr)

    return str(ev(tree))


def command_substitution(code):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        status = run_script(code)
    STATE.subst = status
    return buf.getvalue().rstrip("\n")


def expand_vars(t):
    if "$" not in t:
        return t
    out, i, n = [], 0, len(t)
    while i < n:
        c = t[i]
        if c != "$" or i + 1 >= n:
            out.append(c)
            i += 1
            continue
        d = t[i + 1]
        if d == "(":
            j = _match_paren(t, i + 2)
            if t[i + 2 : i + 3] == "(" and t[j - 1 : j] == ")":  # $(( ... ))
                out.append(_arith(t[i + 3 : j - 1]))
            else:
                out.append(command_substitution(t[i + 2 : j]))
            i = j + 1
        elif d == "{":
            j = t.find("}", i + 2)
            if j < 0:
                out.append(c)
                i += 1
            else:
                out.append(get_var(t[i + 2 : j]))
                i = j + 1
        else:
            m = _VAR_NAME.match(t, i + 1)
            if m:
                out.append(get_var(m.group()))
                i = m.end()
            elif d in "?$#@*!0123456789":
                out.append(get_var(d))
                i += 2
            else:
                out.append(c)
                i += 1
    return "".join(out)


def _glob_or_literal(pattern, literal):
    if any(ch in pattern for ch in "*?["):
        found = sorted(glob.glob(pattern))
        if found:
            return found
    return [literal]


def expand_word(segs, do_glob=True):
    """Turn one tokenized word into a list of final arguments."""
    home = os.path.expanduser("~")
    out, pat = [], []
    unquoted_only, has_dollar = True, False
    for k, (txt, mode) in enumerate(segs):
        if mode == "s":
            out.append(txt)
            pat.append(glob.escape(txt))
            unquoted_only = False
            continue
        if (
            mode == "n"
            and k == 0
            and txt[:1] == "~"
            and (len(txt) == 1 or txt[1] in "/\\")
        ):
            txt = home + txt[1:]
        if "$" in txt:
            has_dollar = True
        val = expand_vars(txt)
        out.append(val)
        if mode == "d":
            pat.append(glob.escape(val))
            unquoted_only = False
        else:
            pat.append(val)
    value = "".join(out)
    if not do_glob:
        return [value]
    if unquoted_only and has_dollar:  # word splitting, like bash
        result = []
        for field in value.split():
            result.extend(_glob_or_literal(field, field))
        return result
    return _glob_or_literal("".join(pat), value)


# ---------------------------------------------------------------------
#  3. PARSER   list -> and_or (&& ||) -> pipeline (|) -> command
#     commands: simple | if | for | while/until | function | { group }
# ---------------------------------------------------------------------
def _plain(segs):
    """Text of a word if it is a single unquoted segment, else None."""
    if len(segs) == 1 and segs[0][1] == "n":
        return segs[0][0]
    return None


class _Parser:
    def __init__(self, tokens):
        self.t = tokens
        self.i = 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def at_op(self, *ops):
        tok = self.peek()
        return tok is not None and tok[0] == "op" and tok[1] in ops

    def kw(self, tok=None):
        tok = tok or self.peek()
        if tok is not None and tok[0] == "word":
            text = _plain(tok[1])
            if text in KEYWORDS:
                return text
        return None

    def at_kw(self, *kws):
        return self.kw() in kws and self.kw() is not None

    def expect_kw(self, word):
        tok = self.peek()
        if tok is None:
            raise Incomplete()
        if self.kw() != word:
            raise ShellSyntaxError(f"expected '{word}'")
        self.i += 1

    def skip_seps(self):
        while self.at_op(";"):
            self.i += 1

    def parse_list(self, stops=()):
        items = []
        self.skip_seps()
        while self.peek() is not None and not (stops and self.at_kw(*stops)):
            node = self.parse_andor()
            sep = ";"
            if self.at_op("&"):
                sep = "&"
                self.i += 1
            elif self.at_op(";"):
                self.i += 1
            items.append((node, sep))
            self.skip_seps()
        return ("list", items)

    def parse_andor(self):
        first = self.parse_pipeline()
        rest = []
        while self.at_op("&&", "||"):
            op = self.peek()[1]
            self.i += 1
            self.skip_seps()
            if self.peek() is None:
                raise Incomplete()
            rest.append((op, self.parse_pipeline()))
        return ("andor", first, rest) if rest else first

    def parse_pipeline(self):
        cmds = [self.parse_command()]
        while self.at_op("|"):
            self.i += 1
            self.skip_seps()
            if self.peek() is None:
                raise Incomplete()
            cmds.append(self.parse_command())
        return ("pipe", cmds) if len(cmds) > 1 else cmds[0]

    def parse_command(self):
        kw = self.kw()
        if kw == "if":
            self.i += 1
            return self.parse_if_rest()
        if kw == "for":
            return self.parse_for()
        if kw in ("while", "until"):
            return self.parse_while()
        if kw == "{":
            self.i += 1
            body = self.parse_list(("}",))
            self.expect_kw("}")
            return body
        if kw == "function":
            self.i += 1
            tok = self.peek()
            if tok is None:
                raise Incomplete()
            name = _plain(tok[1]) if tok[0] == "word" else None
            if not name:
                raise ShellSyntaxError("bad function name")
            self.i += 1
            if (
                self.peek()
                and self.peek()[0] == "word"
                and _plain(self.peek()[1]) == "()"
            ):
                self.i += 1
            return self.parse_function_body(name.rstrip("()") or name)
        tok = self.peek()
        if tok is not None and tok[0] == "word":  # name() { ... }
            text = _plain(tok[1])
            if text and text.endswith("()") and _VAR_NAME.fullmatch(text[:-2]):
                self.i += 1
                return self.parse_function_body(text[:-2])
            nxt = self.t[self.i + 1] if self.i + 1 < len(self.t) else None
            if (
                text
                and _VAR_NAME.fullmatch(text)
                and nxt
                and nxt[0] == "word"
                and _plain(nxt[1]) == "()"
            ):
                self.i += 2
                return self.parse_function_body(text)
        return self.parse_simple()

    def parse_function_body(self, name):
        self.skip_seps()
        if self.peek() is None:
            raise Incomplete()
        if self.kw() != "{":
            raise ShellSyntaxError("function body must start with '{'")
        self.i += 1
        body = self.parse_list(("}",))
        self.expect_kw("}")
        return ("func", name, body)

    def parse_if_rest(self):
        cond = self.parse_list(("then",))
        self.expect_kw("then")
        body = self.parse_list(("elif", "else", "fi"))
        if self.at_kw("elif"):
            self.i += 1
            els = ("list", [(self.parse_if_rest(), ";")])
        elif self.at_kw("else"):
            self.i += 1
            els = self.parse_list(("fi",))
            self.expect_kw("fi")
        else:
            self.expect_kw("fi")
            els = None
        return ("if", cond, body, els)

    def parse_for(self):
        self.i += 1
        tok = self.peek()
        if tok is None:
            raise Incomplete()
        name = _plain(tok[1]) if tok[0] == "word" else None
        if not name or not _VAR_NAME.fullmatch(name):
            raise ShellSyntaxError("bad loop variable")
        self.i += 1
        words = []
        if self.at_kw("in"):
            self.i += 1
            while self.peek() is not None and self.peek()[0] == "word":
                words.append(self.peek()[1])
                self.i += 1
        self.skip_seps()
        self.expect_kw("do")
        body = self.parse_list(("done",))
        self.expect_kw("done")
        return ("for", name, words, body)

    def parse_while(self):
        until = self.kw() == "until"
        self.i += 1
        cond = self.parse_list(("do",))
        self.expect_kw("do")
        body = self.parse_list(("done",))
        self.expect_kw("done")
        return ("while", until, cond, body)

    def parse_simple(self):
        words, redirs = [], []
        while True:
            tok = self.peek()
            if tok is None:
                break
            if tok[0] == "word":
                words.append(tok[1])
                self.i += 1
            elif tok[1] in ("<", ">", ">>"):
                self.i += 1
                target = self.peek()
                if target is None:
                    raise Incomplete()
                if target[0] != "word":
                    raise ShellSyntaxError(f"unexpected '{target[1]}' after '{tok[1]}'")
                redirs.append((tok[1], target[1]))
                self.i += 1
            else:
                break
        if not words and not redirs:
            tok = self.peek()
            raise ShellSyntaxError(
                f"unexpected '{tok[1]}'" if tok else "unexpected end of input"
            )
        return ("simple", words, redirs)


def parse(text):
    return _Parser(tokenize(text)).parse_list()


# ---------------------------------------------------------------------
#  4. EXECUTOR
# ---------------------------------------------------------------------
class _Tee(io.StringIO):
    """Writes through to the real target AND remembers the text (to judge success)."""

    def __init__(self, passthrough):
        super().__init__()
        self.passthrough = passthrough

    def write(self, s):
        self.passthrough.write(s)
        return super().write(s)

    def flush(self):
        self.passthrough.flush()


# Legacy commands only *print* their errors.  Until they `return 1`, a short one-line
# message like these is treated as failure (that is what makes $?, && and || work).
_ERR_RE = re.compile(
    r"(not found|doesn'?t exist|does not exist|missing|denied|invalid|unknown command|"
    r"already exist|not empty|no directory|not a directory|is a directory|a directory|"
    r"not a file|can ?not|no match|no key|are the same file|no folder)",
    re.I,
)


def run_legacy(fn, argv):
    cmd = " ".join(argv)
    tee = _Tee(sys.stdout)
    status = 0
    try:
        with contextlib.redirect_stdout(tee):
            ret = fn(cmd)
            if isinstance(ret, list):
                for line in ret:
                    print(line, end="" if str(line).endswith("\n") else "\n")
            elif isinstance(ret, int) and not isinstance(ret, bool):
                status = ret
    except _Signal:
        raise
    except Exception as e:
        _err(f"{argv[0]}: {e}")
        return 1
    if status == 0:
        text = tee.getvalue().strip()
        if text and "\n" not in text and len(text) < 70 and _ERR_RE.search(text):
            status = 1
    return status


def run_external(argv, stdin_text=None, background=False, text=""):
    if background:
        return _start_background_process(argv, text)
    captured = sys.stdout is not _REAL_STDOUT
    kw = {}
    if stdin_text is not None:
        kw["input"] = stdin_text
        kw["text"] = True
    if captured:
        kw["capture_output"] = True
        kw["text"] = True
    try:
        try:
            proc = subprocess.run(argv, **kw)
        except FileNotFoundError:
            if os.name != "nt":
                raise
            proc = subprocess.run(["cmd", "/c"] + argv, **kw)  # dir, type, ver ...
    except FileNotFoundError:
        _err(f"{argv[0]}: command not found")
        return 127
    except PermissionError:
        _err(f"{argv[0]}: permission denied")
        return 126
    except KeyboardInterrupt:
        print()
        return 130
    if captured:
        sys.stdout.write(proc.stdout or "")
        if proc.stderr:
            sys.stderr.write(proc.stderr)
    return proc.returncode


def _run_shell_builtin(name, args):
    try:
        rc = SHELL_BUILTINS[name](args)
    except (_Signal, KeyboardInterrupt):
        raise
    except Exception as e:
        _err(f"{name}: {e}")
        return 1
    return int(rc) if rc is not None else 0


def call_function(name, args):
    if len(STATE.frames) > 100:
        _err(f"{name}: maximum recursion depth exceeded")
        return 1
    STATE.frames.append(list(args))
    try:
        return exec_node(STATE.functions[name])
    except _Return as r:
        return r.code
    finally:
        STATE.frames.pop()


def dispatch(argv, stdin_text=None, background=False, piped=False):
    name = argv[0]
    internal = name in STATE.functions or name in SHELL_BUILTINS or name in STATE.legacy
    if background and internal:
        return _start_background_thread(
            lambda: dispatch(argv, stdin_text), " ".join(argv)
        )
    if name in STATE.functions:
        return call_function(name, argv[1:])
    if name in SHELL_BUILTINS:
        return _run_shell_builtin(name, argv[1:])
    if name in _FILTERS:
        return _run_filter(name, argv[1:], stdin_text)
    if name in STATE.legacy:
        return run_legacy(STATE.legacy[name], argv)
    return run_external(argv, stdin_text, background, " ".join(argv))


_ASSIGN = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)=(.*)", re.S)


def _split_assignment(segs):
    first = segs[0]
    if first[1] != "n":
        return None
    m = _ASSIGN.fullmatch(first[0])
    if not m:
        return None
    rest = ([(m.group(2), "n")] if m.group(2) else []) + segs[1:]
    return m.group(1), rest or [("", "s")]


def _expand_alias(words, seen=()):
    name = _plain(words[0]) if words else None
    if name is None or name not in STATE.aliases or name in seen:
        return words
    toks = tokenize(STATE.aliases[name])
    if any(t[0] != "word" for t in toks):
        raise _AliasScript(STATE.aliases[name])
    return _expand_alias([t[1] for t in toks] + words[1:], seen + (name,))


def exec_simple(node, stdin_text=None, background=False, piped=False):
    _, words, redirs = node
    assigns = [_split_assignment(w) for w in words]
    if words and all(a is not None for a in assigns):  # X=1  Y=$(pwd)
        STATE.subst = None
        for name, vsegs in assigns:
            value = expand_word(vsegs, do_glob=False)[0]
            STATE.vars[name] = value
            if name in os.environ:
                os.environ[name] = value
        return STATE.subst or 0
    try:
        words = _expand_alias(words)
    except _AliasScript as a:
        return run_script(a.code)
    argv = []
    for w in words:
        argv.extend(expand_word(w))
    out_path, mode = None, "w"
    for op, segs in redirs:
        target = "".join(expand_word(segs, do_glob=False))
        if op == "<":
            try:
                with open(target, "r") as f:
                    stdin_text = f.read()
            except OSError as e:
                print(f"{target}: {e.strerror}")
                return 1
        else:
            out_path, mode = target, ("a" if op == ">>" else "w")
    if not argv:
        if out_path:
            try:
                open(out_path, mode).close()
            except OSError as e:
                print(f"{out_path}: {e.strerror}")
                return 1
        return 0
    if out_path:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            status = dispatch(argv, stdin_text, False, piped)
        try:
            with open(out_path, mode) as f:
                f.write(buf.getvalue())
        except OSError as e:
            print(f"{out_path}: {e.strerror}")
            return 1
        return status
    return dispatch(argv, stdin_text, background, piped)


def exec_pipe(node):
    cmds = node[1]
    stdin, status = None, 0
    for idx, cmd in enumerate(cmds):
        stage_in = stdin
        run = lambda c=cmd, s=stage_in: (
            exec_simple(c, s, piped=True) if c[0] == "simple" else exec_node(c)
        )
        if idx == len(cmds) - 1:
            status = run()
        else:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                run()
            stdin = buf.getvalue()
    return status


def exec_andor(node):
    _, first, rest = node
    status = exec_node(first)
    STATE.status = status
    for op, nxt in rest:
        if (op == "&&" and status == 0) or (op == "||" and status != 0):
            status = exec_node(nxt)
            STATE.status = status
    return status


def exec_list(node):
    status = STATE.status
    for item, sep in node[1]:
        if sep == "&":
            status = _run_in_background(item)
        else:
            status = exec_node(item)
        STATE.status = status
    return status


def _run_in_background(node):
    if node[0] == "simple":
        return exec_simple(node, background=True)
    return _start_background_thread(lambda: exec_node(node), "(compound command)")


def exec_node(node):
    kind = node[0]
    if kind == "simple":
        status = exec_simple(node)
    elif kind == "pipe":
        status = exec_pipe(node)
    elif kind == "andor":
        return exec_andor(node)
    elif kind == "list":
        return exec_list(node)
    elif kind == "if":
        _, cond, body, els = node
        if exec_node(cond) == 0:
            status = exec_node(body)
        elif els is not None:
            status = exec_node(els)
        else:
            status = 0
    elif kind == "for":
        _, name, words, body = node
        items = []
        for w in words:
            items.extend(expand_word(w))
        status = 0
        for item in items:
            STATE.vars[name] = item
            try:
                status = exec_node(body)
            except _Break:
                break
            except _Continue:
                continue
    elif kind == "while":
        _, until, cond, body = node
        status = 0
        while (exec_node(cond) == 0) != until:
            try:
                status = exec_node(body)
            except _Break:
                break
            except _Continue:
                continue
    elif kind == "func":
        STATE.functions[node[1]] = node[2]
        status = 0
    else:
        raise ShellSyntaxError("unknown node " + kind)
    STATE.status = status
    return status


def run_script(text):
    """Parse and run one command line / script.  Returns the exit status."""
    try:
        tree = parse(text)
    except Incomplete:
        _err("minishell: syntax error: unexpected end of input")
        STATE.status = 2
        return 2
    except ShellSyntaxError as e:
        _err(f"minishell: syntax error: {e}")
        STATE.status = 2
        return 2
    try:
        return exec_node(tree)
    except _Signal:
        return STATE.status
    except (ShellSyntaxError, ArithmeticError, SyntaxError) as e:
        _err(f"minishell: {e}")
        STATE.status = 1
        return 1


def read_command(prompt, reader=input, cont_prompt="> "):
    """Read one command; keep asking for lines while it is unfinished
    (open quote, trailing \\, 'if' without 'fi', '{' without '}', trailing && ...)."""
    text = reader(prompt)
    while True:
        try:
            parse(text)
            return text
        except Incomplete:
            text += "\n" + reader(cont_prompt)
        except ShellSyntaxError:
            return text


# ---------------------------------------------------------------------
#  5. OPTION PARSER + TEXT FILTERS  (cat head tail grep wc sort uniq)
#     These read files OR piped / redirected input, and understand flags.
# ---------------------------------------------------------------------
_LONG_FLAGS = {
    "recursive": "r",
    "force": "f",
    "verbose": "v",
    "parents": "p",
    "all": "a",
    "ignore-case": "i",
    "invert-match": "v",
    "count": "c",
    "line-number": "n",
    "human-readable": "h",
    "interactive": "i",
    "no-clobber": "n",
    "number": "n",
    "word-regexp": "w",
    "files-with-matches": "l",
    "fixed-strings": "F",
}


def _parse(args, valued=""):
    """Split args into (flags, positionals).
    Understands  -abc   -n 5   -n5   -5   --long   and  --  (end of options).
    Letters listed in `valued` take a value (e.g. valued="n" for head/tail)."""
    flags, pos, i = {}, [], 0
    while i < len(args):
        a = args[i]
        if a == "--":
            pos.extend(args[i + 1 :])
            break
        if a.startswith("--") and len(a) > 2:
            flags[_LONG_FLAGS.get(a[2:], a[2:])] = True
        elif len(a) > 1 and a[0] == "-":
            if a[1:].isdigit():
                flags["num"] = int(a[1:])
            else:
                j = 1
                while j < len(a):
                    ch = a[j]
                    if ch in valued:
                        rest = a[j + 1 :]
                        if rest:
                            flags[ch] = rest
                        elif i + 1 < len(args):
                            i += 1
                            flags[ch] = args[i]
                        else:
                            raise ValueError(f"option -{ch} needs a value")
                        break
                    flags[ch] = True
                    j += 1
        else:
            pos.append(a)
        i += 1
    return flags, pos


def _int_flag(flags, name, default):
    value = flags.get(name, flags.get("num", default))
    try:
        return int(value)
    except (TypeError, ValueError):
        raise ValueError(f"invalid number: {value}")


def _inputs(cmd, files, stdin_text, err):
    """-> [(filename or None, [lines])].  With no files the piped text is used.
    A bad file prints an error, sets err[0] = 1 and the others are still processed."""
    if not files:
        return [(None, (stdin_text or "").splitlines())]
    out = []
    for f in files:
        if f == "-":
            out.append((None, (stdin_text or "").splitlines()))
            continue
        try:
            with open(f, "r", errors="replace") as fh:
                out.append((f, fh.read().splitlines()))
        except IsADirectoryError:
            _err(f"{cmd}: {f}: Is a directory")
            err[0] = 1
        except OSError as e:
            _err(f"{cmd}: {f}: {e.strerror}")
            err[0] = 1
    return out


def _f_cat(args, text):  # cat [-n] [file ...]
    flags, files = _parse(args)
    err, out, k = [0], [], 0
    for _, lines in _inputs("cat", files, text, err):
        for line in lines:
            k += 1
            out.append(f"{k:>6}\t{line}" if flags.get("n") else line)
    return out, err[0]


def _head_tail(cmd, args, text):  # head/tail [-n N | -N] [-q] [file ...]
    flags, files = _parse(args, "n")
    n = _int_flag(flags, "n", 10)
    err, out = [0], []
    data = _inputs(cmd, files, text, err)
    multi = len(data) > 1 and not flags.get("q")
    for k, (name, lines) in enumerate(data):
        if multi:
            out.append(("\n" if k else "") + f"==> {name or 'standard input'} <==")
        out.extend(lines[:n] if cmd == "head" else (lines[-n:] if n > 0 else []))
    return out, err[0]


def _f_head(args, text):
    return _head_tail("head", args, text)


def _f_tail(args, text):
    return _head_tail("tail", args, text)


def _f_grep(args, text):  # grep [-ivcnlwrFhH] [-e PAT] PATTERN [file ...]
    flags, rest = _parse(args, "e")
    if "e" in flags:
        pattern, paths = flags["e"], rest
    elif rest:
        pattern, paths = rest[0], rest[1:]
    else:
        raise ValueError("missing pattern")
    recursive = flags.get("r") or flags.get("R")
    expr = re.escape(pattern) if flags.get("F") else pattern
    if flags.get("w"):
        expr = r"\b(?:" + expr + r")\b"
    try:
        rx = re.compile(expr, re.I if flags.get("i") else 0)
    except re.error:
        rx = re.compile(re.escape(pattern), re.I if flags.get("i") else 0)
    if recursive and not paths and text is None:
        paths = ["."]
    files = []
    for p in paths:
        if recursive and os.path.isdir(p):
            for root, dirs, names in os.walk(p):
                dirs[:] = sorted(d for d in dirs if not d.startswith("."))
                files.extend(os.path.join(root, n) for n in sorted(names))
        else:
            files.append(p)
    err, out, matched = [0], [], False
    data = _inputs("grep", files, text, err)
    show_name = (len(data) > 1 or recursive) and not flags.get("h")
    for name, lines in data:
        hits = [
            (i, ln)
            for i, ln in enumerate(lines, 1)
            if bool(rx.search(ln)) != bool(flags.get("v"))
        ]
        matched = matched or bool(hits)
        label = (name + ":") if (show_name and name) else ""
        if flags.get("c"):
            out.append(f"{label}{len(hits)}")
        elif flags.get("l"):
            if hits:
                out.append(name or "(standard input)")
        else:
            for i, ln in hits:
                out.append(f"{label}{str(i) + ':' if flags.get('n') else ''}{ln}")
    if err[0] and not matched:
        return out, 2
    return out, (0 if matched else 1)


def _f_wc(args, text):  # wc [-lwcm] [file ...]
    flags, files = _parse(args)
    want = [
        k
        for k, on in (
            ("l", flags.get("l")),
            ("w", flags.get("w")),
            ("c", flags.get("c") or flags.get("m")),
        )
        if on
    ] or ["l", "w", "c"]
    err, out, totals = [0], [], [0, 0, 0]
    data = _inputs("wc", files, text, err)
    for name, lines in data:
        counts = [
            len(lines),
            sum(len(ln.split()) for ln in lines),
            sum(len(ln) + 1 for ln in lines),
        ]
        for i in range(3):
            totals[i] += counts[i]
        cols = [str(counts["lwc".index(k)]) for k in want]
        out.append(" ".join(cols + ([name] if name else [])))
    if len(data) > 1:
        out.append(" ".join([str(totals["lwc".index(k)]) for k in want] + ["total"]))
    return out, err[0]


def _f_sort(args, text):  # sort [-rnuf] [-k N] [file ...]
    flags, files = _parse(args, "k")
    err = [0]
    lines = []
    for _, ls in _inputs("sort", files, text, err):
        lines.extend(ls)
    if flags.get("u"):
        lines = list(dict.fromkeys(lines))

    def key(s):
        t = s
        if "k" in flags:
            parts = s.split()
            idx = int(flags["k"])
            t = parts[idx - 1] if 0 < idx <= len(parts) else ""
        if flags.get("n"):
            m = re.match(r"\s*(-?\d+(?:\.\d+)?)", t)
            return (float(m.group(1)) if m else 0.0, s)
        return t.lower() if flags.get("f") else t

    return sorted(lines, key=key, reverse=bool(flags.get("r"))), err[0]


def _f_uniq(args, text):  # uniq [-c] [-d] [-u] [-i] [file]
    flags, files = _parse(args)
    err, lines = [0], []
    for _, ls in _inputs("uniq", files, text, err):
        lines.extend(ls)
    groups = []
    for line in lines:
        same = groups and (
            (groups[-1][0].lower() == line.lower())
            if flags.get("i")
            else groups[-1][0] == line
        )
        if same:
            groups[-1][1] += 1
        else:
            groups.append([line, 1])
    out = []
    for line, n in groups:
        if flags.get("d") and n < 2:
            continue
        if flags.get("u") and n > 1:
            continue
        out.append(f"{n:>4} {line}" if flags.get("c") else line)
    return out, err[0]


_FILTERS = {
    "cat": _f_cat,
    "head": _f_head,
    "tail": _f_tail,
    "grep": _f_grep,
    "wc": _f_wc,
    "sort": _f_sort,
    "uniq": _f_uniq,
}


def _run_filter(name, args, text):
    try:
        lines, status = _FILTERS[name](args, text)
    except Exception as e:
        _err(f"{name}: {e}")
        return 1
    if lines:
        print("\n".join(lines))
    return status


# ---------------------------------------------------------------------
#  6. JOBS   (&  jobs  fg  bg  kill)
# ---------------------------------------------------------------------
class _Job:
    def __init__(self, jid, text, proc=None, thread=None):
        self.id, self.text, self.proc, self.thread = jid, text, proc, thread

    def state(self):
        if self.proc is not None:
            rc = self.proc.poll()
            if rc is None:
                return "Running"
            if rc in (-15, -9):
                return "Terminated"
            return "Done" if rc == 0 else f"Exit {rc}"
        return "Running" if self.thread.is_alive() else "Done"


def _new_job(text, proc=None, thread=None):
    jid = STATE.next_job
    STATE.next_job += 1
    job = _Job(jid, text + " &", proc, thread)
    STATE.jobs[jid] = job
    return job


def _start_background_process(argv, text):
    kw = {"stdin": subprocess.DEVNULL}
    if os.name == "nt":
        kw["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kw["start_new_session"] = True  # Ctrl+C in the shell must not kill it
    try:
        proc = subprocess.Popen(argv, **kw)
    except FileNotFoundError:
        _err(f"{argv[0]}: command not found")
        return 127
    except PermissionError:
        _err(f"{argv[0]}: permission denied")
        return 126
    job = _new_job(text, proc=proc)
    STATE.last_bg_pid = proc.pid
    print(f"[{job.id}] {proc.pid}")
    return 0


def _start_background_thread(fn, text):
    def work():
        try:
            fn()
        except Exception as e:
            print(e)

    th = threading.Thread(target=work, daemon=True)
    job = _new_job(text, thread=th)
    print(f"[{job.id}] (thread)")
    th.start()
    return 0


def report_finished_jobs():
    """Call before every prompt: prints  [1]+  Done  cmd  for finished jobs."""
    for jid in list(STATE.jobs):
        job = STATE.jobs[jid]
        st = job.state()
        if st != "Running":
            print(f"[{jid}]+  {st:<10} {job.text}")
            del STATE.jobs[jid]


def _find_job(args):
    if not STATE.jobs:
        return None
    if not args:
        return STATE.jobs[max(STATE.jobs)]
    ref = args[0].lstrip("%")
    return STATE.jobs.get(int(ref)) if ref.isdigit() else None


def bi_jobs(args):
    for jid in sorted(STATE.jobs):
        job = STATE.jobs[jid]
        mark = "+" if jid == max(STATE.jobs) else " "
        print(f"[{jid}]{mark}  {job.state():<10} {job.text}")
    for jid in list(STATE.jobs):  # finished jobs were just shown - forget them
        if STATE.jobs[jid].state() != "Running":
            del STATE.jobs[jid]
    return 0


def bi_fg(args):
    job = _find_job(args)
    if job is None:
        _err("fg: no such job")
        return 1
    print(job.text.rstrip(" &"))
    rc = 0
    try:
        if job.proc is not None:
            rc = job.proc.wait()
        else:
            job.thread.join()
    except KeyboardInterrupt:
        if job.proc is not None:
            job.proc.terminate()
        print()
        rc = 130
    STATE.jobs.pop(job.id, None)
    return rc


def bi_bg(args):
    job = _find_job(args)
    if job is None:
        _err("bg: no such job")
        return 1
    if job.proc is not None and hasattr(signal, "SIGCONT"):
        try:
            os.kill(
                job.proc.pid, signal.SIGCONT
            )  # resumes a job stopped with kill -STOP
        except ProcessLookupError:
            _err("bg: job has already finished")
            return 1
    print(f"[{job.id}]+ {job.text}")
    return 0


def _parse_signal(name):
    up = name.upper()
    if up.isdigit():
        return int(up)
    up = up[3:] if up.startswith("SIG") else up
    return {"KILL": 9, "TERM": 15, "INT": 2, "HUP": 1, "STOP": 19, "CONT": 18}.get(up)


def bi_kill(args):
    if not args:
        _err("usage: kill [-SIGNAL] pid|%job ...")
        return 2
    sig, targets = 15, []
    for a in args:
        if a.startswith("-") and not targets:
            sig = _parse_signal(a[1:])
            if sig is None:
                _err(f"kill: invalid signal {a}")
                return 2
        else:
            targets.append(a)
    status = 0
    for t in targets:
        try:
            if t.startswith("%"):
                job = _find_job([t])
                if job is None:
                    _err(f"kill: {t}: no such job")
                    status = 1
                elif job.proc is None:
                    _err(f"kill: {t}: cannot kill a built-in job")
                    status = 1
                elif sig == 9:
                    job.proc.kill()
                elif sig == 15:
                    job.proc.terminate()
                else:
                    job.proc.send_signal(sig)
            elif t.isdigit():
                os.kill(int(t), sig)
            else:
                _err(f"kill: {t}: arguments must be pids or %jobs")
                status = 1
        except ProcessLookupError:
            _err(f"kill: ({t}) - no such process")
            status = 1
        except PermissionError:
            _err(f"kill: ({t}) - permission denied")
            status = 1
    return status


# ---------------------------------------------------------------------
#  7. NEW / REPLACEMENT BUILT-INS  (take an argv list, return exit status)
# ---------------------------------------------------------------------
def bi_echo(args):
    newline, escapes = True, False
    while args and re.fullmatch(r"-[neE]+", args[0]):
        newline = newline and "n" not in args[0]
        escapes = ("e" in args[0]) or (escapes and "E" not in args[0])
        args = args[1:]
    text = " ".join(args)
    if escapes:
        for k, v in (("\\n", "\n"), ("\\t", "\t"), ("\\\\", "\\")):
            text = text.replace(k, v)
    print(text, end="\n" if newline else "")
    return 0


def bi_cd(args):
    target = args[0] if args else "~"
    if target == "-":
        if not STATE.oldpwd:
            _err("cd: OLDPWD not set")
            return 1
        target = STATE.oldpwd
    before = os.getcwd()
    try:
        os.chdir(os.path.expanduser(target))
    except FileNotFoundError:
        _err(f"cd: {target}: No such directory")
        return 1
    except NotADirectoryError:
        _err(f"cd: {target}: Not a directory")
        return 1
    except PermissionError:
        _err(f"cd: {target}: Permission denied")
        return 1
    STATE.oldpwd = before
    if args and args[0] == "-":
        print(os.getcwd())
    return 0


# ---------------------------------------------------------------------
#  7b. FLAG-AWARE FILE COMMANDS  (replace the old string-based versions)
#      rm -rfiv   mkdir -pv   cp -rinv   mv -inv   touch -c   ls -alhRtr1
#      tree -adL N   find -name/-iname/-type/-maxdepth   history N / -c
# ---------------------------------------------------------------------
def _confirm(question):
    try:
        return input(question).strip().lower() in ("y", "yes")
    except EOFError:
        return False


def _refuse_path(p):
    """rm must never delete '.', '..', a drive/filesystem root or the home folder."""
    real = os.path.realpath(p)
    root = os.path.abspath(os.sep)
    return (
        os.path.basename(p.rstrip("/\\")) in (".", "..")
        or real == root
        or os.path.splitdrive(real)[1] in ("", os.sep, "\\")
        or real == os.path.realpath(os.path.expanduser("~"))
    )


def bi_rm(args):  # rm [-rRfiv] file ...
    flags, paths = _parse(args)
    force, rec = flags.get("f"), flags.get("r") or flags.get("R")
    if not paths:
        if force:
            return 0
        _err("rm: missing operand")
        return 1
    if len(paths) > 10 and not force and not flags.get("i"):
        if not _confirm(f"Do you really want to delete {len(paths)} files ?(y/n) "):
            return 1
    status = 0
    for p in paths:
        try:
            if not os.path.lexists(p):
                if not force:
                    _err(f"rm: cannot remove '{p}': No such file or directory")
                    status = 1
                continue
            is_dir = os.path.isdir(p) and not os.path.islink(p)
            if is_dir and not rec:
                _err(f"rm: cannot remove '{p}': Is a directory (use -r)")
                status = 1
                continue
            if is_dir and _refuse_path(p):
                _err(f"rm: refusing to remove '{p}'")
                status = 1
                continue
            if flags.get("i") and not _confirm(f"rm: remove '{p}'? "):
                continue
            shutil.rmtree(p) if is_dir else os.remove(p)
            if flags.get("v"):
                print(f"removed '{p}'")
        except PermissionError:
            _err(f"rm: cannot remove '{p}': Permission denied")
            status = 1
        except OSError as e:
            _err(f"rm: cannot remove '{p}': {e.strerror}")
            status = 1
    return status


def bi_mkdir(args):  # mkdir [-pv] dir ...
    flags, paths = _parse(args)
    if not paths:
        _err("mkdir: missing operand")
        return 1
    status = 0
    for p in paths:
        try:
            if flags.get("p"):
                os.makedirs(p, exist_ok=True)
            else:
                os.mkdir(p)
            if flags.get("v"):
                print(f"mkdir: created directory '{p}'")
        except FileExistsError:
            _err(f"mkdir: cannot create directory '{p}': File exists")
            status = 1
        except FileNotFoundError:
            _err(
                f"mkdir: cannot create directory '{p}': No such file or directory (use -p)"
            )
            status = 1
        except PermissionError:
            _err(f"mkdir: cannot create directory '{p}': Permission denied")
            status = 1
    return status


def bi_touch(args):  # touch [-c] file ...
    flags, paths = _parse(args)
    if not paths:
        _err("touch: missing file operand")
        return 1
    status = 0
    for p in paths:
        try:
            if os.path.exists(p):
                os.utime(p, None)  # update the modified time
            elif not flags.get("c"):
                open(p, "a").close()
        except PermissionError:
            _err(f"touch: cannot touch '{p}': Permission denied")
            status = 1
        except OSError as e:
            _err(f"touch: cannot touch '{p}': {e.strerror}")
            status = 1
    return status


def _dest_for(src, dest, dest_is_dir):
    return (
        os.path.join(dest, os.path.basename(src.rstrip("/\\"))) if dest_is_dir else dest
    )


def bi_cp(args):  # cp [-rRinv] src ... dest
    flags, paths = _parse(args)
    if len(paths) < 2:
        _err("cp: missing destination operand")
        return 1
    *sources, dest = paths
    dest_is_dir = os.path.isdir(dest)
    if len(sources) > 1 and not dest_is_dir:
        _err(f"cp: target '{dest}' is not a directory")
        return 1
    status = 0
    for src in sources:
        target = _dest_for(src, dest, dest_is_dir)
        try:
            if not os.path.exists(src):
                _err(f"cp: cannot stat '{src}': No such file or directory")
                status = 1
                continue
            if os.path.exists(target) and (
                flags.get("n")
                or (flags.get("i") and not _confirm(f"cp: overwrite '{target}'? "))
            ):
                continue
            if os.path.isdir(src):
                if not (flags.get("r") or flags.get("R")):
                    _err(f"cp: -r not specified; omitting directory '{src}'")
                    status = 1
                    continue
                if os.path.abspath(target).startswith(os.path.abspath(src) + os.sep):
                    _err(f"cp: cannot copy a directory, '{src}', into itself")
                    status = 1
                    continue
                shutil.copytree(src, target, dirs_exist_ok=True)
            else:
                shutil.copy2(src, target)
            if flags.get("v"):
                print(f"'{src}' -> '{target}'")
        except shutil.SameFileError:
            _err(f"cp: '{src}' and '{target}' are the same file")
            status = 1
        except PermissionError:
            _err(f"cp: cannot copy '{src}': Permission denied")
            status = 1
        except OSError as e:
            _err(f"cp: {e}")
            status = 1
    return status


def bi_mv(args):  # mv [-inv] src ... dest   (also renames: mv old new)
    flags, paths = _parse(args)
    if len(paths) < 2:
        _err("mv: missing destination operand")
        return 1
    *sources, dest = paths
    dest_is_dir = os.path.isdir(dest)
    if len(sources) > 1 and not dest_is_dir:
        _err(f"mv: target '{dest}' is not a directory")
        return 1
    status = 0
    for src in sources:
        target = _dest_for(src, dest, dest_is_dir)
        try:
            if not os.path.lexists(src):
                _err(f"mv: cannot stat '{src}': No such file or directory")
                status = 1
                continue
            if os.path.exists(target):
                if flags.get("n") or (
                    flags.get("i") and not _confirm(f"mv: overwrite '{target}'? ")
                ):
                    continue
                if not os.path.isdir(target):
                    os.remove(target)
            shutil.move(src, target)
            if flags.get("v"):
                print(f"renamed '{src}' -> '{target}'")
        except PermissionError:
            _err(f"mv: cannot move '{src}': Permission denied")
            status = 1
        except (shutil.Error, OSError) as e:
            _err(f"mv: cannot move '{src}': {e}")
            status = 1
    return status


def _human(size):
    for unit in ("B", "K", "M", "G"):
        if size < 1024:
            return f"{size:.0f}{unit}" if unit == "B" else f"{size:.1f}{unit}"
        size /= 1024
    return f"{size:.1f}T"


def bi_ls(args):  # ls [-alhRtr1d] [path ...]
    flags, paths = _parse(args)
    paths = paths or ["."]
    status = 0

    def names_in(folder):
        names = os.listdir(folder)
        if not flags.get("a"):
            names = [n for n in names if not n.startswith(".")]
        if flags.get("t"):
            names.sort(
                key=lambda n: os.path.getmtime(os.path.join(folder, n)), reverse=True
            )
        else:
            names.sort(key=str.lower)
        if flags.get("r"):
            names.reverse()
        return names

    def line(folder, name):
        if not flags.get("l"):
            return name
        full = os.path.join(folder, name)
        try:
            st = os.stat(full)
        except OSError:
            return name
        kind = "d" if os.path.isdir(full) else "-"
        size = _human(st.st_size) if flags.get("h") else str(st.st_size)
        when = datetime.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M")
        return f"{kind} {size:>10} {when} {name}"

    def show_dir(folder, header):
        if header:
            print(f"{folder}:")
        try:
            names = names_in(folder)
        except OSError as e:
            _err(f"ls: {folder}: {e.strerror}")
            return 1
        for n in names:
            print(line(folder, n))
        rc = 0
        if flags.get("R"):
            for n in names:
                sub = os.path.join(folder, n)
                if os.path.isdir(sub) and not os.path.islink(sub):
                    print()
                    rc |= show_dir(sub, True)
        return rc

    header = len(paths) > 1 or bool(flags.get("R"))
    for idx, p in enumerate(paths):
        if os.path.isdir(p) and not flags.get("d"):
            if idx:
                print()
            status |= show_dir(p, header)
        elif os.path.exists(p):
            print(line(os.path.dirname(p) or ".", os.path.basename(p)))
        else:
            _err(f"ls: {p}: No such file or directory")
            status = 1
    return status


def bi_tree(args):  # tree [-a] [-d] [-L depth] [path]
    flags, paths = _parse(args, "L")
    root = paths[0] if paths else "."
    max_depth = int(flags["L"]) if "L" in flags else None
    if not os.path.isdir(root):
        _err(f"tree: {root}: No such directory")
        return 1
    counts = [0, 0]  # dirs, files

    def walk(folder, prefix, depth):
        try:
            names = sorted(os.listdir(folder), key=str.lower)
        except OSError as e:
            print(f"{prefix}[{e.strerror}]")
            return
        if not flags.get("a"):
            names = [n for n in names if not n.startswith(".")]
        if flags.get("d"):
            names = [n for n in names if os.path.isdir(os.path.join(folder, n))]
        for i, n in enumerate(names):
            last = i == len(names) - 1
            full = os.path.join(folder, n)
            is_dir = os.path.isdir(full)
            print(prefix + ("|_____" if last else "|-----") + n)
            counts[0 if is_dir else 1] += 1
            if (
                is_dir
                and not os.path.islink(full)
                and (max_depth is None or depth < max_depth)
            ):
                walk(full, prefix + ("        " if last else "|       "), depth + 1)

    print(root)
    walk(root, "", 1)
    print(f"\n{counts[0]} directories, {counts[1]} files")
    return 0


def bi_find(args):  # find [path] [-name G] [-iname G] [-type f|d] [-maxdepth N]
    name = iname = kind = maxdepth = None  # old style still works:  find NAME [folder]
    positional, i = [], 0
    while i < len(args):
        a = args[i]
        if a in ("-name", "-iname", "-type", "-maxdepth") and i + 1 < len(args):
            val = args[i + 1]
            if a == "-name":
                name = val
            elif a == "-iname":
                iname = val
            elif a == "-type":
                kind = val
            else:
                maxdepth = int(val)
            i += 2
        else:
            positional.append(a)
            i += 1
    if (
        name is None
        and iname is None
        and kind is None
        and maxdepth is None
        and positional
    ):
        name = positional[0]
        start = positional[1] if len(positional) > 1 else "."
    else:
        start = positional[0] if positional else "."
    if not os.path.isdir(start):
        _err(f"find: {start}: No such directory")
        return 1
    found = False
    base_depth = start.rstrip("/\\").count(os.sep)
    for root, dirs, files in os.walk(start):
        depth = root.rstrip("/\\").count(os.sep) - base_depth + 1
        if maxdepth is not None and depth > maxdepth:
            dirs[:] = []
            continue
        entries = []
        if kind in (None, "d"):
            entries += dirs
        if kind in (None, "f"):
            entries += files
        for n in entries:
            ok = (name is None or fnmatch.fnmatchcase(n, name)) and (
                iname is None or fnmatch.fnmatch(n.lower(), iname.lower())
            )
            if ok:
                print(os.path.join(root, n))
                found = True
    if not found:
        _err("File not found")
        return 1
    return 0


def bi_history(args):  # history [N] | history -c
    if args and args[0] == "-c":
        cmd_list.clear()
        return 0
    n = int(args[0]) if args and args[0].isdigit() else len(cmd_list)
    start = max(len(cmd_list) - n, 0)
    for i, text in enumerate(cmd_list[start:], start=start + 1):
        print(f"{i:>5}  {text}")
    return 0


def bi_true(args):
    return 0


def bi_false(args):
    return 1


def _test(args):
    if not args:
        return 1
    if args[0] == "!":
        return 0 if _test(args[1:]) != 0 else 1
    if len(args) == 1:
        return 0 if args[0] != "" else 1
    if len(args) == 2:
        op, a = args
        checks = {
            "-e": os.path.exists,
            "-f": os.path.isfile,
            "-d": os.path.isdir,
            "-r": lambda p: os.access(p, os.R_OK),
            "-w": lambda p: os.access(p, os.W_OK),
            "-x": lambda p: os.access(p, os.X_OK),
            "-s": lambda p: os.path.exists(p) and os.path.getsize(p) > 0,
            "-z": lambda s: s == "",
            "-n": lambda s: s != "",
        }
        if op in checks:
            return 0 if checks[op](a) else 1
    if len(args) == 3:
        a, op, b = args
        if op in ("=", "=="):
            return 0 if a == b else 1
        if op == "!=":
            return 0 if a != b else 1
        nums = {
            "-eq": lambda x, y: x == y,
            "-ne": lambda x, y: x != y,
            "-lt": lambda x, y: x < y,
            "-gt": lambda x, y: x > y,
            "-le": lambda x, y: x <= y,
            "-ge": lambda x, y: x >= y,
        }
        if op in nums:
            return 0 if nums[op](int(a), int(b)) else 1
    _err("test: bad expression")
    return 2


def bi_test(args):
    return _test(args)


def bi_bracket(args):
    if not args or args[-1] != "]":
        _err("[: missing ']'")
        return 2
    return _test(args[:-1])


def bi_alias(args):
    if not args:
        for k in sorted(STATE.aliases):
            print(f"alias {k}='{STATE.aliases[k]}'")
        return 0
    status = 0
    for a in args:
        if "=" in a:
            k, v = a.split("=", 1)
            STATE.aliases[k] = v
        elif a in STATE.aliases:
            print(f"alias {a}='{STATE.aliases[a]}'")
        else:
            _err(f"alias: {a}: not found")
            status = 1
    return status


def bi_unalias(args):
    if args and args[0] == "-a":
        STATE.aliases.clear()
        return 0
    status = 0
    for a in args:
        if STATE.aliases.pop(a, None) is None:
            _err(f"unalias: {a}: not found")
            status = 1
    return status


def bi_export(args):
    if not args:
        for k in sorted(os.environ):
            print(f"export {k}={os.environ[k]}")
        return 0
    for a in args:
        if "=" in a:
            k, v = a.split("=", 1)
            STATE.vars[k] = v
        else:
            k, v = a, get_var(a)
        os.environ[k] = v
    return 0


def bi_return(args):
    raise _Return(_to_int(args[0]) if args else STATE.status)


def bi_break(args):
    raise _Break()


def bi_continue(args):
    raise _Continue()


def bi_sleep(args):
    try:
        time.sleep(float(args[0]))
    except (IndexError, ValueError):
        _err("usage: sleep SECONDS")
        return 1
    except KeyboardInterrupt:
        print()
        return 130
    return 0


def bi_source(args):
    if not args:
        _err("usage: source FILE [args]")
        return 2
    try:
        with open(args[0], "r") as f:
            code = f.read()
    except OSError as e:
        _err(f"source: {args[0]}: {e.strerror}")
        return 1
    STATE.frames.append(list(args[1:]))
    try:
        return run_script(code)
    finally:
        STATE.frames.pop()


SHELL_BUILTINS = {
    "echo": bi_echo,
    "cd": bi_cd,
    "ls": bi_ls,
    "true": bi_true,
    "false": bi_false,
    "test": bi_test,
    "[": bi_bracket,
    "alias": bi_alias,
    "unalias": bi_unalias,
    "export": bi_export,
    "return": bi_return,
    "break": bi_break,
    "continue": bi_continue,
    "jobs": bi_jobs,
    "fg": bi_fg,
    "bg": bi_bg,
    "kill": bi_kill,
    "source": bi_source,
    ".": bi_source,
    "rm": bi_rm,
    "mkdir": bi_mkdir,
    "touch": bi_touch,
    "cp": bi_cp,
    "mv": bi_mv,
    "tree": bi_tree,
    "find": bi_find,
    "history": bi_history,
}
if (
    shutil.which("sleep") is None
):  # Windows has no sleep; elsewhere the real one is killable as a job
    SHELL_BUILTINS["sleep"] = bi_sleep


# ---------------------------------------------------------------------
#  8. TAB COMPLETION + SYNTAX HIGHLIGHTING + LINE READER
# ---------------------------------------------------------------------
_EXEC_CACHE = None


def _path_commands():
    global _EXEC_CACHE
    if _EXEC_CACHE is None:
        names = {}
        exts = tuple(
            e.lower() for e in os.environ.get("PATHEXT", ".EXE;.BAT;.CMD").split(";")
        )
        for folder in os.environ.get("PATH", "").split(os.pathsep):
            try:
                entries = os.listdir(folder)
            except OSError:
                continue
            for f in entries:
                if os.name == "nt":
                    base, ext = os.path.splitext(f)
                    if ext.lower() in exts:
                        names[base.lower()] = 1
                else:
                    p = os.path.join(folder, f)
                    if os.access(p, os.X_OK) and os.path.isfile(p):
                        names[f] = 1
        _EXEC_CACHE = sorted(names)
    return _EXEC_CACHE


def _builtin_names():
    names = (
        list(SHELL_BUILTINS)
        + list(STATE.legacy)
        + list(STATE.functions)
        + list(STATE.aliases)
    )
    return names + [k for k in KEYWORDS if k not in ("{", "}")]


def _complete_path(text):
    if text == "~":
        return ["~" + os.sep]
    expanded = os.path.expanduser(text)
    dirname, base = os.path.split(expanded)
    folder = dirname or "."
    prefix = text[: len(text) - len(base)]
    try:
        entries = sorted(os.listdir(folder))
    except OSError:
        return []
    out = []
    for e in entries:
        if e.startswith(base) and (base.startswith(".") or not e.startswith(".")):
            slash = os.sep if os.path.isdir(os.path.join(folder, e)) else ""
            out.append(prefix + e + slash)
    return out


def complete(text, first_word):
    """All completions for `text`; first_word=True means it is in command position."""
    if text.startswith("$"):
        names = dict.fromkeys(list(STATE.vars) + list(os.environ))
        return sorted("$" + n for n in names if n.startswith(text[1:]))
    if first_word and "/" not in text and os.sep not in text:
        names = dict.fromkeys(_builtin_names() + _path_commands())
        return sorted(n for n in names if n.startswith(text))
    return _complete_path(text)


def _is_first_word(prefix):
    last = re.split(r"&&|\|\||[;&|]", prefix)[-1]
    return not last.strip()


_HL = re.compile(
    r"""
    (?P<comment>(?<!\S)\#.*)
  | (?P<ws>\s+)
  | (?P<str>'[^']*'?|"(?:\\.|[^"\\])*"?)
  | (?P<var>\$\{[^}]*\}?|\$\(|\$[A-Za-z_][A-Za-z0-9_]*|\$[?$#@*!0-9])
  | (?P<op>&&|\|\||>>|[;|&<>])
  | (?P<word>[^\s;|&<>'"$#]+)
  | (?P<other>.)
""",
    re.X | re.S,
)


def highlight_fragments(line):
    """[(style, text), ...] covering `line` - used by prompt_toolkit."""
    frags, expect_cmd = [], True
    for m in _HL.finditer(line):
        kind, text = m.lastgroup, m.group()
        keep_cmd = False
        if kind == "ws":
            style = ""
        elif kind == "comment":
            style = "fg:ansibrightblack"
        elif kind == "str":
            style, expect_cmd = "fg:ansiyellow", False
        elif kind == "var":
            style, expect_cmd = "fg:ansicyan", False
        elif kind == "op":
            style, expect_cmd = "fg:ansimagenta", text in ("&&", "||", ";", "|", "&")
        elif kind == "word":
            if expect_cmd and text in KEYWORDS:
                style = "fg:ansimagenta bold"
                keep_cmd = text in (
                    "if",
                    "then",
                    "elif",
                    "else",
                    "do",
                    "while",
                    "until",
                    "{",
                )
            elif expect_cmd and _ASSIGN.fullmatch(
                text
            ):  # FOO=1 cmd  -> cmd is still the command
                style, keep_cmd = "fg:ansicyan", True
            elif expect_cmd:
                known = text in _builtin_names() or shutil.which(text) is not None
                style = "fg:ansigreen bold" if known else "fg:ansired"
            elif text.startswith("-"):
                style = "fg:ansibrightblack"
            elif (
                "/" in text or "\\" in text or os.path.exists(os.path.expanduser(text))
            ):
                style = "fg:ansiblue"
            else:
                style = ""
            expect_cmd = keep_cmd
        else:
            style = ""
        frags.append((style, text))
    return frags


def get_line_reader():
    """Best available input function: prompt_toolkit (Tab + live highlighting),
    else readline (Tab only), else plain input()."""
    try:
        from prompt_toolkit import PromptSession
        from prompt_toolkit.completion import Completer, Completion
        from prompt_toolkit.formatted_text import ANSI
        from prompt_toolkit.lexers import Lexer
    except ImportError:
        return _readline_reader()

    class _Completer(Completer):
        def get_completions(self, document, complete_event):
            before = document.text_before_cursor
            word = re.search(r"[^\s;|&<>]*$", before).group()
            first = _is_first_word(before[: len(before) - len(word)])
            for m in complete(word, first):
                yield Completion(m, start_position=-len(word))

    class _Lexer(Lexer):
        def lex_document(self, document):
            lines = document.lines
            return lambda i: highlight_fragments(lines[i])

    session = PromptSession(
        completer=_Completer(), lexer=_Lexer(), complete_while_typing=False
    )
    return lambda prompt: session.prompt(ANSI(prompt))


def _readline_reader():
    try:
        import readline
    except ImportError:  # Windows: pip install pyreadline3
        return input

    def completer(text, state):
        if state == 0:
            before = readline.get_line_buffer()[: readline.get_begidx()]
            completer.matches = complete(text, _is_first_word(before))
        return completer.matches[state] if state < len(completer.matches) else None

    completer.matches = []
    readline.set_completer(completer)
    readline.set_completer_delims(" \t\n;|&<>")
    if "libedit" in (readline.__doc__ or ""):
        readline.parse_and_bind("bind ^I rl_complete")
    else:
        readline.parse_and_bind("tab: complete")
    return input
