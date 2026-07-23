from prompt_tools import logscreen, template_menu, prompt
from menus.generation_menu import generation_loop
from menus.checking_menu import checking_loop
from menus.ending_menu import ending_byes, handle_invalid_input

main_intro = [
    "Random Password Generator",
    "Welcome to my humble 'n' handy tool :-)",
    "Let's get started !"
]

main_choices = [
    "(1) Generate a password.",
    "(2) Check your own password against rules.",
    "(3) Exit the program.",
]

def main_loop():
    logscreen(main_intro)
    template_menu(main_choices)
    choice = prompt(':')

    if choice == '1':
        generation_loop(main_loop)
    elif choice == '2':
        checking_loop(main_loop)
    elif choice == '3':
        ending_byes()
    else:
        if handle_invalid_input():
            main_loop()
