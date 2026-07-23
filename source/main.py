# This file will only serve as the launching point of this project.

import traceback
from menus.main_menu import main_loop

def main():
    try:
        main_loop()
    except Exception as e:
        print("\n\n===== CRASH REPORT =====")
        traceback.print_exc()
        print("========================\n")

if __name__ == "__main__":
    main()