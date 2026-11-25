"""
Generic text menus. This is the only file that calls input() and print().

Controls:
    numbered menu : a number, 'b' = back, 'q' = quit
    input prompt  : ':b' = back, ':q' = quit
"""

WIDTH = 60


class BackSignal(Exception):
    """The user wants to go back to the previous menu."""


class QuitSignal(Exception):
    """The user wants to leave the program."""


def header(title):
    """Print a title between two lines of '='."""
    print("\n" + "=" * WIDTH)
    print(title.center(WIDTH))
    print("=" * WIDTH)


def choose(title, labels, intro="", back_label="Back"):
    """Show a numbered menu. Return the chosen index, or None for back."""
    while True:
        header(title)
        if intro:
            print(intro + "\n")
        for number, label in enumerate(labels, start=1):
            print(f"  {number}) {label}")
        print(f"  b) {back_label}")
        print("  q) Quit")

        raw = input("\nChoose an option: ").strip().lower()
        if raw == "b":
            return None
        if raw == "q":
            raise QuitSignal
        if raw.isdigit() and 1 <= int(raw) <= len(labels):
            return int(raw) - 1
        print(f"  Please enter a number from 1 to {len(labels)}, 'b' or 'q'.")


def ask(param):
    """Ask for one parameter until param.parse accepts the input."""
    if param.help:
        print(f"  ({param.help})")
    while True:
        raw = input(f"{param.prompt}: ")
        if raw.strip() == ":b":
            raise BackSignal
        if raw.strip() == ":q":
            raise QuitSignal
        try:
            return param.parse(raw)
        except ValueError as error:
            print(f"  {error}")


def run_tool(tool):
    """Describe a tool, collect its inputs, run it and show the result."""
    header(tool.name)
    print(tool.description)
    print("\nType ':b' at any prompt to go back, ':q' to quit.\n")

    use_example = False
    if tool.example:
        answer = input("Use the built-in example? [y/N]: ").strip().lower()
        use_example = answer.startswith("y")

    values = {}
    try:
        for param in tool.params:
            if use_example:
                raw = tool.example[param.name]
                print(f"{param.prompt}: {raw}")
                values[param.name] = param.parse(raw)
            else:
                values[param.name] = ask(param)
    except BackSignal:
        return

    try:
        result = tool.run(**values)
        print("\nResult:\n" + tool.show(result))
    except ValueError as error:
        print(f"\n  {error}")
    input("\nPress Enter to continue...")


def run_algorithm(algorithm):
    """Menu of one algorithm's tools. Returns when the user goes back."""
    while True:
        index = choose(
            algorithm.name, [t.name for t in algorithm.tools], intro=algorithm.summary
        )
        if index is None:
            return
        run_tool(algorithm.tools[index])


def run_section(section):
    """Menu of the algorithms in one section."""
    while True:
        index = choose(section.name, [a.name for a in section.algorithms])
        if index is None:
            return
        run_algorithm(section.algorithms[index])


def run_main(title, intro, sections):
    """Top-level menu listing every section."""
    while True:
        index = choose(title, [s.name for s in sections], intro, back_label="Exit")
        if index is None:
            return
        run_section(sections[index])


def launch(menu_function, *args):
    """Run a menu, exiting cleanly on quit, Ctrl+C or Ctrl+D."""
    try:
        menu_function(*args)
    except (QuitSignal, KeyboardInterrupt, EOFError):
        pass
    print("\nGoodbye.")