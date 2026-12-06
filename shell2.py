import sys, os, shutil
from colorama import Fore, init, Back
import glob
import utils
import commands

SHELL_DIR = os.path.dirname(os.path.abspath(__file__))
history_path = os.path.join(SHELL_DIR, "history.txt")
help_path = os.path.join(SHELL_DIR, "help.txt")

# The old command table.  Built once (it used to be rebuilt on every loop).
# commands.py calls these as  function("cmd arg1 arg2")  exactly like before.
command_pallete = {  # parser  content
    "exit": commands.exit,
    "cls": commands.clear,
    "clear": commands.clear,
    "history": commands.history,
    "pwd": commands.pwd,
    "mkdir": commands.mkdir,
    "rmdir": commands.rmdir,
    "cd": commands.cd,
    "ls": commands.ls,
    "touch": commands.touch,
    "rm": commands.Remove,
    "cat": commands.cat,
    "echo": commands.echo,
    "mv": commands.move,
    "cp": commands.copy,
    "tree": commands.tree,
    "find": commands.find,
    "grep": commands.grep,
    "head": commands.head,
    "tail": commands.tail,
    "wc": commands.wc,
    "sort": commands.sorting,
    "set": commands.set,
    "env": commands.env,
    "unset": commands.unset,
    "help": commands.help,
}
commands.register_legacy(command_pallete)

# Tab completion (+ live syntax highlighting if `pip install prompt_toolkit`)
read_line = commands.get_line_reader()

print("MiniShell V2.0")
print("Type 'help' for commands: ")
current_color = Fore.WHITE

while True:
    try:
        commands.report_finished_jobs()          # "[1]+  Done  python app.py &"
        prompt = current_color + f"{os.getcwd()}\\MiniShell:>"
        command = commands.read_command(prompt, read_line)   # handles multi-line input
        if not command.strip():
            continue
        commands.cmd_list.append(command)
        with open(history_path, "a") as file:
            file.write(command + "\n")
        if command.split()[0] == "color":        # was: `"color" in command` (matched any line containing the word)
            current_color = utils.color(command)
        else:
            commands.run_script(command)         # && || | ; & $() $? quotes aliases functions loops
    except KeyboardInterrupt:                    # Ctrl+C no longer kills the shell
        print()
        commands.STATE.status = 130
    except EOFError:                             # Ctrl+D
        print()
        commands.exit("exit")
    except Exception as e:
        print(e)
