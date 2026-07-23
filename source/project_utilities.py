import string
import secrets
import re
import os
from prompt_tools import prompt, handle_invalid_input, logscreen

general_rules = {
    "lowercase": string.ascii_lowercase,
    "uppercase": string.ascii_uppercase,
    "digits": string.digits,
    "symbols": string.punctuation,
    "custom": ""
}

_default_rules = {
    "lowercase": (True, 0),
    "uppercase": (True, 0),
    "digits":    (True, 0),
    "symbols":   (True, 0),
    "custom":    (False, 0)
}

def generate_password(length: int = 8, rules: dict = None, customs : str = "", blacklist: bool = False) -> str:
    '''
    This function generates a random password based on length and rules.
    Parameters:
    - length: The desired length of the password.
    - rules: A dictionary specifying which character types to include/exclude
             and their minimum counts.
             (True, N)  -> include this character type, require at least N of them.
             (False, _) -> exclude this character type entirely.
             Any rule not listed defaults to (True, 0): allowed, no minimum.
    Returns:
    - a string representing a random password.
    Example:
    generate_password(length=12, rules={"lowercase": (True, 1), "symbols": (False, 0)})
    '''

    # just to warn the unwarned.
    if length > 999:
        logscreen(["Length is over 999. It may need some time to generate a password ..."], cls_screen=False)
    
    # this allows for custom list support, will be needed later,
    # especially if i decide to allow files as custom lists.
    general_rules["custom"] = customs

    # Merge passed rules over defaults so unlisted types are still allowed.
    merged = {**_default_rules, **(rules or {})}
    if sum(min_count for _, (enabled, min_count) in merged.items() if enabled) > length:
        raise ValueError("Minimum counts exceed desired length.")

    active_rules = {k: v for k, v in general_rules.items()}
    if blacklist and customs:
        for key in active_rules:
            if key != "custom":
                active_rules[key] = ''.join(c for c in active_rules[key] if c not in customs)

    while True:
        alphabet = ""
        for rule, (enabled, _) in merged.items():
            if enabled and rule in active_rules:
                alphabet += active_rules[rule]

        if not alphabet:
            raise ValueError("No rules enabled. Please enable at least one rule.")

        password = ''.join(secrets.choice(alphabet) for _ in range(length))
        if match_rules(password, merged, active_rules):
            return password

def match_rules(password: str, rules: dict, active_rules: dict) -> bool:
    # collect all chars covered by enabled rules
    enabled_chars = set()
    for rule, (enabled, _) in rules.items():
        if enabled:
            enabled_chars.update(active_rules.get(rule, ''))

    for rule, (enabled, min_count) in rules.items():
        chars = set(active_rules.get(rule, ''))
        if not enabled:
            # only fail if the char isn't covered by any enabled rule
            exclusive_chars = chars - enabled_chars
            if any(c in exclusive_chars for c in password):
                return False
        if enabled and sum(c in chars for c in password) < min_count:
            return False
    return True

def get_rule_selection(text: str, available_rules: dict[str, tuple[bool, int]] = _default_rules) -> list[str]:
    rule_mapping = {i + 1: rule for i, rule in enumerate(available_rules)}  # {1: "lowercase", 2: "uppercase", ...}
    while True:
        raw = prompt(text)
        digits = re.findall(r'[1-9]', raw)
        if digits:
            selection = list(dict.fromkeys(int(d) for d in digits))
            if all(d in rule_mapping for d in selection):
                return [rule_mapping[d] for d in selection]  # return rule names, not digits
        handle_invalid_input()
