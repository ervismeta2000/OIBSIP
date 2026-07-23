import os
import sys
import shutil
from textwrap import wrap

columns, _ = shutil.get_terminal_size()
border_char = "="
border = border_char * columns

farewells = "H'well, that was it then. It was fun ! Bye bye !"
typing_slip = [ 
    "Do you want to try again ?", 
]

def handle_invalid_input(custom_banner : str = None) -> bool | None:
    while True:
        if custom_banner == None:
            logscreen(typing_slip, cls_screen=False)
        else:
            logscreen(custom_banner, cls_screen=False)
        user_stays = prompt("(y / n): ").strip().lower()
        if user_stays in ('y', 'yes', 'yeah'):
            return True
        elif user_stays in ('n', 'no', 'nah'):
            for line in box_text(farewells, columns):
                print(line)
            sys.exit(0)
        else:
            continue

def try_get_int_input(text: str) -> int:
    while True:
        try:
            return int(prompt(text))
        except (ValueError, IndexError):
            logscreen(["Please enter a valid number."], cls_screen=False)

def box_text(text: str, cols: int = columns, dw : bool = True, rw : bool = True) -> list[str]:
    return [f"{border_char}{line.center(cols - 2)}{border_char}" for line in wrap(text, cols - 2, drop_whitespace=dw, replace_whitespace=rw)]

def clear_line(columns: int) -> None:
    sys.stdout.write("\r\033[2K")
    sys.stdout.flush()

def clear_screen() -> None:
    try:
        os.system("cls" if os.name == "nt" else "clear")
    except Exception:
        print(f"This function is only implemented for POSIX and Windows systems.\n{Exception}")

def banner_lines(values: list[int]) -> list[str]:
    lines = []
    for value in values:
        bits = "0" if value == 0 else bin(value)[2:]
        art = "".join("#" if bit == "1" else " " for bit in bits)
        lines.append(f"{border_char}{art.center(columns - 2)}{border_char}")
    return lines

def logscreen(intro : list[str], prompt_key : bool = False, cls_screen : bool = True) -> None:
    if cls_screen: clear_screen()
    print(border)
    for line in intro:
        for i in box_text(line, columns):
            print(i)
    if prompt_key: prompt("Press any key to continue...", columns, True)

def template_menu(choices : list[str]) -> None:
    lch = max(len(i) for i in choices)
    ch0 = [i.ljust(lch) for i in choices]
    for line in ch0:
        for i in box_text(line, columns, False, False):
            print(i)

def prompt(text: str, columns: int = columns, non_input: bool = False) -> str:
    if not sys.stdin.isatty():
        return input("".join(box_text(text, columns)))

    if os.name == "posix":
        import tty
        import termios

        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        typed = ""

        try:
            tty.setraw(fd)

            if non_input:
                clear_line(columns)
                sys.stdout.write(box_text(text, columns)[0])
                sys.stdout.flush()
                char = sys.stdin.read(1)
                clear_line(columns)
                sys.stdout.write("\n")
                sys.stdout.flush()
                return char

            while True:
                clear_line(columns)
                prompt_text = box_text(f"{text}{typed}", columns)[0]
                sys.stdout.write(prompt_text)
                sys.stdout.flush()

                char = sys.stdin.read(1)
                if char in ("\n", "\r"):
                    sys.stdout.write("\n")
                    sys.stdout.flush()
                    break
                if char == "\x7f":
                    typed = typed[:-1]
                else:
                    typed += char

            clear_line(columns)
            return typed
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

    elif os.name == "nt":
        import msvcrt

        typed = ""

        if non_input:
            clear_line(columns)
            sys.stdout.write(box_text(text, columns)[0])
            sys.stdout.flush()
            char = msvcrt.getch()
            clear_line(columns)
            sys.stdout.write("\n")
            sys.stdout.flush()
            return char.decode(errors="ignore")

        while True:
            clear_line(columns)
            prompt_text = box_text(f"{text}{typed}", columns)[0]
            sys.stdout.write(prompt_text)
            sys.stdout.flush()

            char = msvcrt.getch()
            if char in (b"\r", b"\n"):
                sys.stdout.write("\n")
                sys.stdout.flush()
                break
            if char == b"\x08":
                typed = typed[:-1]
            else:
                typed += char.decode(errors="ignore")

        clear_line(columns)
        return typed

    raise NotImplementedError("This function is only implemented for POSIX and Windows systems.")
