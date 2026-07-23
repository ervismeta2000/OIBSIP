import hashlib
import urllib.request
import pyperclip
from prompt_tools import logscreen, template_menu, prompt, box_text, try_get_int_input, handle_invalid_input
from project_utilities import match_rules, get_rule_selection, general_rules, _default_rules
from menus.ending_menu import ending_loop

checking_intro = [
    "Oh, so you want to check ? Interesting...",
    "Oh well, let's do it hastly then ;-)",
    "Please choose your way of input:",
]

checking_choices = [
    "(1) Paste from your clipboard.",
    "(2) Write out the password.",
]

getting_the_p_words = [
    "H'well, I got this text:",
    "Is this your password ?",
]

inputing_password_word = [
    "All right, let's get your password !",
    "Please insert it here:",
]

rule_or_internet_words = [
    "Well, now that I have your password,",
    "how do you want to check it ?",
]

rule_or_internet_choices = [
    "(1) By rules (default ones or your own).",
    "(2) By breach database (HaveIBeenPwned).",
    "(3) Both.",
]

rules_intro = [
    "What rules should I check against ?",
]

rules_choices = [
    "(1) Default rules.",
    "(2) Custom rules.",
]

custom_rules_intro = [
    "Which character types do you require ?",
    "for example: 1+2+3 or 3, 2, 4 or 1234",
    "however you want them",
]

custom_rules_choices = [
    "(1) Lowercase letters.",
    "(2) Uppercase letters.",
    "(3) Digits.",
    "(4) Symbols.",
]

custom_minimums_intro = [
    "Do you want to set minimums for each ?",
]

custom_minimums_numbers = [
    f"Minimum number of {name + ' letters' if name in ('lowercase', 'uppercase') else name}: "
    for name in _default_rules.keys()
    if name != "custom"
]

def _get_password() -> str | None:
    '''Asks the user how they want to input the password and returns it.'''
    logscreen(checking_intro)
    template_menu(checking_choices)
    choice = try_get_int_input(':')

    if choice == 1:
        the_passwd = pyperclip.paste()
        if not the_passwd.strip():
            logscreen(["Clipboard is empty ! Please copy a password first."], cls_screen=False)
            return None
    elif choice == 2:
        logscreen(inputing_password_word, cls_screen=False)
        the_passwd = prompt(':')
        if not the_passwd.strip():
            logscreen(["You didn't type anything !"], cls_screen=False)
            return None
    else:
        handle_invalid_input()
        return None

    logscreen([getting_the_p_words[0], the_passwd, getting_the_p_words[1]], cls_screen=False)
    confirm = prompt('(y / n): ').strip().lower()
    if confirm in ('y', 'yes', 'yeah'):
        return the_passwd
    elif confirm in ('n', 'no', 'nah'):
        return _get_password()  # let them try again
    else:
        handle_invalid_input()
        return None

def _get_rules() -> tuple[dict, dict]:
    '''Asks the user for default or custom rules. Returns (rules, active_rules).'''
    logscreen(rules_intro)
    template_menu(rules_choices)
    choice = try_get_int_input(':')
    active_rules = {k: v for k, v in general_rules.items()}

    if choice == 1:
        return _default_rules, active_rules

    elif choice == 2:
        logscreen(custom_rules_intro)
        template_menu(custom_rules_choices)
        choices = get_rule_selection(':', _default_rules)

        logscreen(custom_minimums_intro)
        wants_minimums = prompt('(y / n): ').strip().lower()

        if wants_minimums in ('y', 'yes', 'yeah'):
            logscreen(["Let's set those minimums !"], cls_screen=False)
            choices_dict = {}
            for name, text in zip(choices, custom_minimums_numbers):
                choices_dict[name] = try_get_int_input(text)
            rules = {
                key: ((key in choices), choices_dict.get(key, 0))
                for key, _ in _default_rules.items()
            }
        else:
            rules = {
                key: ((key in choices), 0)
                for key, _ in _default_rules.items()
            }
        return rules, active_rules

    else:
        handle_invalid_input()
        return _default_rules, active_rules

def check_password_by_rules(password: str, on_restart=None) -> None:
    rules, active_rules = _get_rules()

    # build a detailed report line by line
    report = ["=== Rule check ==="]

    # length
    length = len(password)
    length_ok = length >= 8
    report.append(f"Length: {length} characters ({'OK' if length_ok else 'too short, min 8'})")

    # per rule
    all_pass = length_ok
    for rule, (enabled, min_count) in rules.items():
        if rule == "custom":
            continue
        chars = active_rules.get(rule, "")
        count = sum(c in chars for c in password)
        label = rule.capitalize()

        if not enabled:
            if any(c in chars for c in password):
                report.append(f"{label}: present but not allowed ✗")
                all_pass = False
            # if not enabled and not present, just skip it from the report
        else:
            if min_count > 0:
                ok = count >= min_count
                report.append(f"{label}: {count} (need at least {min_count}) {'✓' if ok else '✗'}")
                if not ok:
                    all_pass = False
            else:
                present = count > 0
                report.append(f"{label}: {count} ({'present' if present else 'none'})")

    report.append(f"Overall: {'PASS ✓' if all_pass else 'FAIL ✗'}")
    logscreen(report, cls_screen=False)

    ending = ending_loop()
    if ending is True:
        check_password_by_rules(password, on_restart)
    elif ending is False:
        on_restart()

def check_password_by_breach(password: str, on_restart=None) -> None:
    logscreen(["Checking against known breaches ...", "This may take a moment."], cls_screen=False)

    try:
        # k-anonymity: only send first 5 chars of the SHA1 hash
        sha1 = hashlib.sha1(password.encode('utf-8')).hexdigest().upper()
        prefix, suffix = sha1[:5], sha1[5:]

        url = f"https://api.pwnedpasswords.com/range/{prefix}"
        req = urllib.request.Request(url, headers={"User-Agent": "RPG-checker"})
        with urllib.request.urlopen(req, timeout=5) as response:
            body = response.read().decode('utf-8')

        # scan response for our suffix
        count = 0
        for line in body.splitlines():
            hash_suffix, n = line.split(':')
            if hash_suffix == suffix:
                count = int(n)
                break

        if count > 0:
            result = [
                "=== Breach check ===",
                f"FOUND in {count:,} known data breaches. ✗",
                "Do not use this password !",
            ]
        else:
            result = [
                "=== Breach check ===",
                "Not found in any known breach. ✓",
                "Good sign ! (but still follow good password rules)",
            ]

    except Exception:
        result = [
            "=== Breach check ===",
            "Breach check unavailable.",
            "Could not reach the HaveIBeenPwned API.",
            "Please check your internet connection and try again.",
        ]

    logscreen(result, cls_screen=False)

    ending = ending_loop()
    if ending is True:
        check_password_by_breach(password, on_restart)
    elif ending is False:
        on_restart()

def checking_loop(on_restart=None) -> None:
    the_passwd = _get_password()
    if the_passwd is None:
        return

    logscreen(rule_or_internet_words, cls_screen=False)
    template_menu(rule_or_internet_choices)
    roi_choice = try_get_int_input(':')

    if roi_choice == 1:
        check_password_by_rules(the_passwd, on_restart)
    elif roi_choice == 2:
        check_password_by_breach(the_passwd, on_restart)
    elif roi_choice == 3:
        check_password_by_rules(the_passwd, on_restart)
        check_password_by_breach(the_passwd, on_restart)
    else:
        if handle_invalid_input():
            checking_loop(on_restart)
