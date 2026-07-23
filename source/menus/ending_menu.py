import sys
from prompt_tools import logscreen, template_menu, box_text, handle_invalid_input, farewells, try_get_int_input

ending_intro = [
    "Care to do it again ?",
    "Or do you want to start from beginning ?",
]

ending_choices = [
    "(1) Do this again.",
    "(2) Go to the main menu.",
    "(3) Exit the program."
]

def ending_loop() -> bool | None:
    logscreen(ending_intro, cls_screen=False)
    template_menu(ending_choices)
    choice = try_get_int_input(':')
    # this down here can look lazy, but better this way
    # then trying list shenningans for nothing :-)
    if   choice == 1: return True
    elif choice == 2: return False
    elif choice == 3: ending_byes()
    else: handle_invalid_input() # safety net; what if the option is not available ?

def ending_byes():
    for line in box_text(farewells):
        print(line)
    sys.exit(0)
