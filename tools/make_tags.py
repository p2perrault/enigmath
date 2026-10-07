import re
from pathlib import Path
import argparse
bp=breakpoint

def extract_tags(tex):
    before_section, after_section = tex.split(r'\mysection')[:2]
    title, author, date = after_section.split(r'}')[:3]
    tags = [title[1:], author[1:], date[1:]]
    for line in before_section.splitlines():
        line = line.strip()
        if line.startswith("%"):
            tag = line[1:].strip()
            if tag:
                tags.append(tag)
    return tags

def format_number(x):
    if abs(x - round(x)) < 1e-12:
        return str(int(round(x)))
    s = f"{x:.1f}"
    s = s.rstrip('0').rstrip('.') if '.' in s else s
    return s

def extract_indicators(text):
    difficulties = []
    computers = []
    for line in text.splitlines():
        m = re.search(r'\\indicators\{([0-9.]+)\}\{([0-9.]+)\}', line)
        if m:
            difficulty, computer = m.groups()
            difficulties.append(float(difficulty))
            computers.append(float(computer))
    return difficulties, computers

def main():
    parser = argparse.ArgumentParser(description="Extract tags from enigmas")
    parser.add_argument("-b", "--base", help="base folder", default="../public/enigmas")
    parser.add_argument("-e", "--enigma", help="Run only one enigma (folder name)")
    parser.add_argument(
        "-l", "--language",
        default=None,
        help="Filter enigmas by language folder (e.g. fr, en)"
    )
    args = parser.parse_args()

    base = Path(args.base)
    if not base.exists():
        raise SystemExit("Error: public/enigmas/ does not exist")

    # find all public/enigmas/*/text.tex
    tex_files = [base / f"{args.enigma}/{args.language}/text.tex"] if args.enigma else list(base.glob(f"*/{args.language}/text.tex"))
    if not tex_files:
        raise SystemExit("No text.tex files found under public/enigmas/*/")

    for tex_path in tex_files:
        out_path = tex_path.parent / "tags.txt"
        tex = tex_path.read_text(encoding='utf-8')
        text = tex.split(r'\subsection')[1]

        # tags
        tags = extract_tags(tex)

        # indicators
        hotpep, laptop = extract_indicators(text)
        
        out_lines = []
        out_lines.append(' '.join([format_number(h) for h in hotpep]))
        out_lines.append(' '.join(format_number(l) for l in laptop))
        out_lines.extend(tags)

        out_path.write_text("\n".join(out_lines) + "\n", encoding='utf-8')

        print(f"Wrote {out_path} (hotpep={hotpep}, laptop={laptop})")

if __name__ == '__main__':
    main()