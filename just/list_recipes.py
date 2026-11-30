"""Print project help using the documentation in the Just files."""

import json
import os
import subprocess
import sys


def print_rows(rows):
    width = max((length for length, _, _ in rows), default=0)
    for length, label, description in rows:
        padding = " " * (width - length + 2)
        print(f"  {label}{padding}{description}".rstrip())


def recipe_help(doc):
    summary, _, details = doc.partition("\n")
    usage = ""
    if details.startswith("Usage: "):
        usage, _, details = details.removeprefix("Usage: ").partition("\n")

    details, _, examples = details.partition("Examples:\n")
    arguments = []
    options = []
    for line in details.splitlines():
        label, _, description = line.strip().partition("  ")
        rows = options if label.startswith("-") else arguments
        rows.append((label, description.lstrip()))
    return summary, usage, arguments, options, examples.rstrip()


def has_command_options(options):
    return any(label != "-h, --help" for label, _ in options)


def print_recipe(invocation, doc, blue, foreground):
    summary, usage, arguments, options, examples = recipe_help(doc)
    print(summary)
    option_marker = "[OPTIONS]" if has_command_options(options) else ""
    syntax = " ".join(part for part in (invocation, option_marker, usage) if part)
    print(f"\nUsage: {syntax}")
    for heading, rows in (("Arguments", arguments), ("Options", options)):
        if rows:
            print(f"\n{heading}:")
            print_rows([(len(label), f"{blue}{label}{foreground}", description) for label, description in rows])
    if examples:
        print(f"\nExamples:\n{examples}")


def main():
    path = sys.argv[1:]
    if path in (["-h"], ["--help"]):
        path = ["help"]
    result = subprocess.run(["just", "--dump", "--dump-format", "json"], stdout=subprocess.PIPE, text=True)
    if result.returncode:
        return result.returncode

    module = json.loads(result.stdout)
    remaining = path.copy()
    while remaining and remaining[0] in module["modules"]:
        module = module["modules"][remaining.pop(0)]

    use_color = sys.stdout.isatty() and not os.environ.get("NO_COLOR") and os.environ.get("TERM") != "dumb"
    yellow, blue, foreground = ("\033[33m", "\033[34m", "\033[39m") if use_color else ("", "", "")

    invocation = " ".join(["just", *path])
    if remaining:
        recipe = module["recipes"].get(remaining[0])
        if len(remaining) != 1 or not recipe or recipe["private"]:
            print(f"找不到命令：{invocation}。运行 just help 查看可用命令。", file=sys.stderr)
            return 1
        print_recipe(invocation, recipe["doc"] or "", blue, foreground)
        return 0

    entries = {}
    for name, recipe in sorted(module["recipes"].items()):
        if recipe["private"]:
            continue
        summary, usage, _, options, _ = recipe_help(recipe["doc"] or "")
        signature = name
        if has_command_options(options):
            signature += " [OPTIONS]"
        if usage:
            signature += f" {usage}"
        entries[signature] = summary
    entries.update({f"{name} <CMD>": child["doc"] or "" for name, child in sorted(module["modules"].items())})
    rows = []
    for signature, summary in entries.items():
        name, space, argument = signature.partition(" ")
        label = f"{yellow}{name}{foreground}"
        if argument:
            label += f"{space}{blue}{argument}{foreground}"
        rows.append((len(signature), label, summary))

    if module["doc"]:
        print(f"{module['doc']}\n")
    print(f"Usage: {invocation} [CMD]")
    print("\nCommands:")
    print_rows(rows)

    help_path = " ".join(["just help", *path, "<CMD>"])
    print(f"\n查看单个命令的用法：{help_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
