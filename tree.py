#!/usr/bin/env python3
"""
tree.py — Print the arborescence of a repository.

Usage:
    python tree.py [PATH] [OPTIONS]

Options:
    -d, --depth INT       Max depth (default: unlimited)
    -a, --all             Include hidden files/dirs (dotfiles)
    -i, --ignore LIST     Comma-separated names to ignore
                          (default: .git,__pycache__,.DS_Store,node_modules)
    -o, --output FILE     Write output to a file instead of stdout
    --dirs-only           Show directories only
    -h, --help            Show this help message

Examples:
    python tree.py .
    python tree.py /my/project --depth 3
    python tree.py . --all --ignore .git,dist
    python tree.py . --output structure.txt
"""

import os
import sys
import argparse

DEFAULT_IGNORE = {".git", "__pycache__", ".DS_Store", "node_modules", ".venv", "venv"}

# Box-drawing characters
BRANCH  = "├── "
LAST    = "└── "
PIPE    = "│   "
BLANK   = "    "


def build_tree(
    path: str,
    prefix: str = "",
    depth: int = -1,
    show_hidden: bool = False,
    ignore: set = None,
    dirs_only: bool = False,
    lines: list = None,
) -> list[str]:
    if lines is None:
        lines = []
    if ignore is None:
        ignore = DEFAULT_IGNORE

    if depth == 0:
        return lines

    try:
        entries = sorted(os.scandir(path), key=lambda e: (not e.is_dir(), e.name.lower()))
    except PermissionError:
        lines.append(prefix + "[permission denied]")
        return lines

    # Filter entries
    entries = [
        e for e in entries
        if e.name not in ignore
        and (show_hidden or not e.name.startswith("."))
        and (not dirs_only or e.is_dir())
    ]

    for i, entry in enumerate(entries):
        is_last = i == len(entries) - 1
        connector = LAST if is_last else BRANCH
        lines.append(prefix + connector + entry.name + ("/" if entry.is_dir() else ""))

        if entry.is_dir():
            extension = BLANK if is_last else PIPE
            build_tree(
                entry.path,
                prefix=prefix + extension,
                depth=depth - 1 if depth > 0 else -1,
                show_hidden=show_hidden,
                ignore=ignore,
                dirs_only=dirs_only,
                lines=lines,
            )

    return lines


def count_entries(lines: list[str]) -> tuple[int, int]:
    dirs  = sum(1 for l in lines if l.endswith("/"))
    files = len(lines) - dirs
    return dirs, files


def main():
    parser = argparse.ArgumentParser(
        description="Print the arborescence of a repository.",
        add_help=False,
    )
    parser.add_argument("path", nargs="?", default=".", help="Root path (default: .)")
    parser.add_argument("-d", "--depth",     type=int, default=-1,      help="Max depth (-1 = unlimited)")
    parser.add_argument("-a", "--all",       action="store_true",        help="Include hidden files")
    parser.add_argument("-i", "--ignore",    default="",                 help="Extra names to ignore (comma-separated)")
    parser.add_argument("-o", "--output",    default="",                 help="Write to file instead of stdout")
    parser.add_argument("--dirs-only",       action="store_true",        help="Show directories only")
    parser.add_argument("-h", "--help",      action="help",              help="Show help")
    args = parser.parse_args()

    root = os.path.abspath(args.path)
    if not os.path.isdir(root):
        print(f"Error: '{root}' is not a directory.", file=sys.stderr)
        sys.exit(1)

    ignore = DEFAULT_IGNORE.copy()
    if args.ignore:
        ignore.update(n.strip() for n in args.ignore.split(",") if n.strip())

    lines = build_tree(
        root,
        depth=args.depth,
        show_hidden=args.all,
        ignore=ignore,
        dirs_only=args.dirs_only,
    )

    dirs, files = count_entries(lines)
    header = f"{root}/"
    summary = f"\n{dirs} director{'ies' if dirs != 1 else 'y'}, {files} file{'s' if files != 1 else ''}"
    if args.dirs_only:
        summary = f"\n{dirs} director{'ies' if dirs != 1 else 'y'}"

    output = "\n".join([header] + lines) + summary

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output + "\n")
        print(f"Saved to {args.output}")
    else:
        print(output)


if __name__ == "__main__":
    main()