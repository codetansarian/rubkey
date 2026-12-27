import os
import sys
import threading

_COLORS = {"red": 31, "green": 32, "yellow": 33, "cyan": 36, "magenta": 35, "gray": 90}

_lock = threading.Lock()

if os.name == "nt":
    os.system("")


def _paint(text, color):
    code = _COLORS.get(color)
    if code is None or not sys.stdout.isatty():
        return text
    return f"\033[{code}m{text}\033[0m"


def write(text="", color=None, end="\n"):
    with _lock:
        sys.stdout.write(_paint(str(text), color) + end)
        sys.stdout.flush()


def error(text):
    write(text, "red")


def success(text):
    write(text, "green")


def warn(text):
    write(text, "yellow")


def info(text):
    write(text, "cyan")


def gray(text):
    write(text, "gray")


def docs_line(url):
    write("Documentation & Source Code:")
    write(url)


def please_wait():
    write("Please wait...")


def bot_running():
    write("RubKey bot run...")


def api_error(method, status, detail, message):
    lines = ["", "  rubika botapi error", f"  method   : {method}", f"  status   : {status}"]
    if detail:
        lines.append(f"  detail   : {detail}")
    if message:
        lines.append(f"  message  : {message}")
    lines.append("")
    write("\n".join(lines), "red")


def invalid_token():
    write("Invalid token", "red")


def handler_error(update, exc):
    write("  handler crashed while processing an update", "red")
    write(f"  update : {update}", "gray")
    write(f"  {type(exc).__name__}: {exc}", "red")
    write("")
