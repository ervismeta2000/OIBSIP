import pyperclip
import string
from prompt_tools import logscreen, template_menu, prompt, box_text, try_get_int_input, handle_invalid_input
from project_utilities import generate_password, get_rule_selection, _default_rules
from menus.ending_menu import ending_loop

generation_intro = [
    "All right, let's generate a password for ya !",
    "What options do you  need for your password ?",
]

generation_choices = [
    "(1) Only Lowercase letters.",
    "(2) Only Uppercase letters.",
    "(3) Only Digits.",
    "(4) Only Symbols.",
    "(5) A combination of them.",
    "(6) All of them.",
    "(7) Custom list.", 
]

get_generation_intro = [
    "Okay, please enter your desired combination:",
    "for example: 1+2+3 or 3, 2, 4 or 1234", 
    "however you want them", 
]

get_generation_choices = [
    "(1) Lowercase letters.", 
    "(2) Uppercase letters.", 
    "(3) Digits.", 
    "(4) Symbols.", 
]

get_generation_option_intro = [
    "Do you want to set minimums for each ?", 
    "( i know you do :-) )", 
]

get_generation_option_numbers = [
    f"Minimum number of {name + ' letters' if name in ('lowercase', 'uppercase') else name}: " 
    for name in _default_rules.keys() 
    if name != "custom"
]

non_valid_length_words = [
    "You must enter a length equal or bigger than 8.", 
    "(today's standarts, huh ...)", 
]

custom_list_intro = [
    "All right, you got it boss !", 
    "Let's learn your letters of the day !"
]

custom_wh_bh_intro = [
    "So, I got your list now.", 
    "Do you wanna use just this list ?", 
    "Or use it to exclude 'em from the general pool ?", 
]

custom_wh_bh_choices = [
    "(1) Only use my letters to generate the password.", # Whitelist (wh)
    "(2) Exclude my letters from  the general pool.",    # Blacklist (bh)
]

def copy_loop(length: int = 8, rules: dict = None, custom: str = "", blacklist: bool = False):
    try:
        password = generate_password(length, rules, custom, blacklist)
    except Exception as e:
        logscreen([str(e)], cls_screen=False)
        return
    gp_words = ["Well, here is your password:", password, "So ... do you want to copy it ?"]
    logscreen(gp_words)
    copy_choice = prompt("(y / n)").strip().lower()
    if copy_choice in ('y', "yes", "yeah"):
        pyperclip.copy(password)
        print('\n'.join(box_text("You just copied your new password !")))
    elif copy_choice in ('n', "no", "nah"):
        print('\n'.join(box_text("Heh, just askin' ...")))

def generation_loop(on_restart = None) -> bool | None:
    custom_list = ""
    blacklist = False
    logscreen(generation_intro)
    template_menu(generation_choices)
    choice = try_get_int_input(':')
    default_bools = [False for _ in range(len(_default_rules))]

    if choice in (1,2,3,4): # all single-class options
        default_bools[choice - 1] = True
        new_rules = {key:(new_bool, min_limit) for ((key, (_, min_limit)), new_bool) in zip(_default_rules.items(), default_bools)}

    elif choice == 5: # combination option

        # first part, the option selection
        logscreen(get_generation_intro)
        template_menu(get_generation_choices)
        choices = get_rule_selection(':', _default_rules)

        # second part, minimum limit for each option chosen
        logscreen(get_generation_option_intro)
        ggo_choice = prompt("(y / n): ").strip().lower()

        if ggo_choice in ('y', "yes", "yeah"):
            logscreen(["Yeah, let's get this over !"], cls_screen = False)
            choices_numbers = []
            for name, text in zip(choices, get_generation_option_numbers):
                choices_numbers.append((name, try_get_int_input(text)))
            choices_dict = dict(choices_numbers)
            new_rules = {
                key: ((key in choices), choices_dict.get(key, 0))
                for key, _ in _default_rules.items()
            }
        elif ggo_choice in ('n', "no", "nah"):
            print('\n'.join(box_text("Heh, just askin' ...")))
            new_rules = {key: ((key in choices), min_limit) for key, (_, min_limit) in _default_rules.items()}
    
    elif choice == 6: # all of them (except the customs); this is the default for generate_password
        new_rules = _default_rules
    
    elif choice == 7: # the choice of customs.
        while True:
            logscreen(custom_list_intro)
            user_letters = prompt("Enter your characters: ")
            custom_list = ''.join(c for c in user_letters if c in string.printable and c not in '\t\n\r\x0b\x0c')
            if not custom_list:
                handle_invalid_input()

            # custom letter list confirmation
            logscreen([f"Got these characters: {custom_list}", "Is this correct ?"], cls_screen=False)
            confirm = prompt("(y / n)").strip().lower()
            if confirm in ('y', "yes", "yeah"):
                # custom letter list usage decision
                logscreen(custom_wh_bh_intro)
                template_menu(custom_wh_bh_choices)
                wh_bh_choice = try_get_int_input(':')  # ← renamed to avoid shadowing outer 'choice'
                if wh_bh_choice == 1:
                    new_rules = {key: (key == "custom", 0) for key in _default_rules}
                elif wh_bh_choice == 2:
                    new_rules = _default_rules
                    blacklist = True
                else:
                    handle_invalid_input()
                break
            elif confirm in ('n', "no", "nah"):
                continue
            else:
                handle_invalid_input()
    
    else:
        if handle_invalid_input():
            generation_loop(on_restart)

    while True:
        length = try_get_int_input("Please enter the desired length: ")
        if length >= 8:
            if custom_list:
                copy_loop(length, new_rules, custom_list, blacklist)
            else:
                copy_loop(length, new_rules)
                
            ending = ending_loop()
            if ending is True:
                generation_loop(on_restart)
            elif ending is False:
                on_restart()
            else:
                break
        else:
            logscreen(non_valid_length_words)
            if handle_invalid_input() is True:
                continue
