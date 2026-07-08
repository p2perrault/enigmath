import zipfile
from pathlib import Path
import os
import shutil
import sys
import re
import json
import argparse
from datetime import datetime

TRANSLATOR = {
    "fr" : {
        r"{Télécharger le code~}" : r"{Télécharger le code~}",
        r"usepackage[french]{babel}" : r"usepackage[french]{babel}",
        r"{\scriptsize \color{gray!80} Par \textbf{#2}, le #3}" : r"{\scriptsize \color{gray!80} Par \textbf{#2}, le #3}",
        r"\newtheorem*{lemma}{Lemme}" : r"\newtheorem*{lemma}{Lemme}",
        r"\newtheorem*{remark}{Remarque}" : r"\newtheorem*{remark}{Remarque}",
        r"\newtheorem*{theorem}{Théorème}" : r"\newtheorem*{theorem}{Théorème}",
        r"\newtheorem*{notation}{Notation}" : r"\newtheorem*{notation}{Notation}",
        r"\newtheorem*{definition}{Définition}" : r"\newtheorem*{definition}{Définition}",
        },
    "en" : {
        r"{Télécharger le code~}" : r"{Download the code~}",
        r"usepackage[french]{babel}" : r"usepackage[english]{babel}",
        r"{\scriptsize \color{gray!80} Par \textbf{#2}, le #3}" : r"{\scriptsize \color{gray!80} By \textbf{#2}, on #3}",
        r"\newtheorem*{lemma}{Lemme}" : r"\newtheorem*{lemma}{Lemma}",
        r"\newtheorem*{remark}{Remarque}" : r"\newtheorem*{remark}{Remark}",
        r"\newtheorem*{theorem}{Théorème}" : r"\newtheorem*{theorem}{Theorem}",
        r"\newtheorem*{notation}{Notation}" : r"\newtheorem*{notation}{Notation}",
        r"\newtheorem*{definition}{Définition}" : r"\newtheorem*{definition}{Definition}",
        },
}

MONTHS_EN = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
MONTHS_FR = [
    "janvier", "février", "mars", "avril", "mai", "juin",
    "juillet", "août", "septembre", "octobre", "novembre", "décembre",
]

# Matches \mysection{Title}{Author}{Date} and captures the date (3rd) argument
MYSECTION_RE = re.compile(r'(\\mysection\{[^}]*\}\{[^}]*\}\{)([^}]*)(\})')


def slugify_folder(name):
    return re.sub(r'^(\d+-)+', '', name)


def load_published_dates(json_path="published-enigmas.json"):
    """Read published-enigmas.json and return {slug: 'YYYY-MM-DD'} for
    entries that actually have a date."""
    path = Path(json_path)
    if not path.exists():
        print(f"Warning: {json_path} not found, dates will not be updated.")
        return {}

    data = json.loads(path.read_text(encoding="utf-8"))
    date_map = {}
    for entry in data:
        folder = entry.get("folder", "")
        date = entry.get("date", "")
        if not folder or not date:
            continue
        date_map[slugify_folder(folder)] = date
    return date_map


def format_date(iso_date, language):
    """Convert 'YYYY-MM-DD' into the display format used in \\mysection."""
    dt = datetime.strptime(iso_date, "%Y-%m-%d")
    if language == "fr":
        return f"{dt.day} {MONTHS_FR[dt.month - 1]} {dt.year}"
    return f"{MONTHS_EN[dt.month - 1]} {dt.day}, {dt.year}"


def update_mysection_date(text, new_date):
    """Replace the date argument of \\mysection{...}{...}{...} with new_date."""
    return MYSECTION_RE.sub(
        lambda m: f"{m.group(1)}{new_date}{m.group(3)}", text, count=1
    )


def apply_published_date(enigma_name, language, date_map):
    """Patch the \\mysection date in enigmas/{enigma_name}/{language}/text.tex
    using the date found in published-enigmas.json. Returns the (possibly
    unchanged) text.tex content."""
    text_path = Path(f"enigmas/{enigma_name}/{language}/text.tex")
    content = text_path.read_text(encoding="utf-8")

    slug = slugify_folder(enigma_name)
    iso_date = date_map.get(slug)
    if iso_date:
        new_date = format_date(iso_date, language)
        content = update_mysection_date(content, new_date)
    else:
        print(f"Warning: no published date for '{enigma_name}' (slug '{slug}'), keeping existing date.")

    return content

def update_gitignore_from_json(json_path="published-enigmas.json"):
    """Rebuild the dynamic public/enigmas/... rules in .gitignore based on
    published-enigmas.json, and return the list of paths (relative to repo
    root) that should be untracked from git if they were previously committed."""
    GITIGNORE_PATH = Path("../.gitignore")

    path = Path(json_path)
    if not path.exists():
        print(f"Warning: {json_path} not found, .gitignore will not be updated.")
        return []

    data = json.loads(path.read_text(encoding="utf-8"))
    content = GITIGNORE_PATH.read_text().splitlines()

    # remove previous dynamic entries
    content = [
        line for line in content
        if not line.startswith("public/enigmas/")
    ]

    new_entries = []
    for entry in data:
        folder = entry.get("folder", "")
        has_pdf = entry.get("pdf", False)
        if not folder or has_pdf:
            continue
        new_entries.append(f"public/enigmas/{folder}/*/solution.pdf")

    content.extend(new_entries)

    GITIGNORE_PATH.write_text("\n".join(content) + "\n")

    if new_entries:
        print("Added to .gitignore:")
        for e in new_entries:
            print(f"  {e}")
    else:
        print("No .gitignore entries needed (all PDFs marked as published).")

    return new_entries

def copytree_no_overwrite(src, dst):
    for root, dirs, files in os.walk(src):
        rel_path = os.path.relpath(root, src)
        dst_root = os.path.join(dst, rel_path) if rel_path != "." else dst

        os.makedirs(dst_root, exist_ok=True)

        # Copy files only if they don't exist in dst
        for file in files:
            src_file = os.path.join(root, file)
            dst_file = os.path.join(dst_root, file)

            if not os.path.exists(dst_file):
                shutil.copy2(src_file, dst_file)

        # Ensure directories exist
        for d in dirs:
            os.makedirs(os.path.join(dst_root, d), exist_ok=True)

def main(language, target_enigma=None, date_map=None):
    if date_map is None:
        date_map = load_published_dates()

    if target_enigma is None:
        enigmas = [enigma for enigma in Path("enigmas").iterdir()]
    elif len(target_enigma) == 1:
        enigmas = [Path("enigmas") / target_enigma[0]]
    else:
        enigmas = [Path("enigmas") / enigma for enigma in target_enigma]
    for enigma in enigmas:
        if enigma.is_dir():
            Path("solution.tex").write_text(
                eval(
                    "Path('main.tex').read_text(encoding='utf-8')"
                    ".replace(r'\\input{all.tex}', rf'\\input{{enigmas/{enigma.name}/{language}/text.tex}}')"
                    + "".join(f".replace({old!r}, {new!r})" for old, new in TRANSLATOR[language].items())
                ),
                encoding="utf-8"
            )

            # Patch the \mysection date with the value from published-enigmas.json,
            # then add the \newpage before the Solution section for compilation.
            text_content = apply_published_date(enigma.name, language, date_map)
            text_content = text_content.replace(
                r"\subsection*{Solution}", r"\newpage\subsection*{Solution}"
            )
            Path(f'enigmas/{enigma.name}/{language}/text.tex').write_text(
                text_content, encoding="utf-8"
            )

            os.system("lualatex solution")
            os.system("bibtex solution")
            os.system("lualatex solution")
            os.system("lualatex solution")
            os.system(f"scp solution.pdf enigmas/{enigma.name}/{language}/solution.pdf")

            # Revert only the \newpage tweak; keep the corrected date.
            Path(f'enigmas/{enigma.name}/{language}/text.tex').write_text(
                Path(f'enigmas/{enigma.name}/{language}/text.tex').read_text(encoding='utf-8').replace(
                    r"\newpage\subsection*{Solution}", r"\subsection*{Solution}"
                ), encoding="utf-8"
                )

    os.system(f"rm solution*")

    for enigma in enigmas:
        print(f"===> {enigma}")
        os.system(f'"{sys.executable}" make_tags.py -l {language} -e {enigma.name} -b enigmas')
        os.system(f'"{sys.executable}" make_md.py -l {language} -e {enigma.name} -b enigmas')

def template(language):
    template_zip = Path("template.zip")
    Path("solution.tex").write_text(
        eval(
            "Path('main.tex').read_text(encoding='utf-8')"
            ".replace(r'\\input{all.tex}', rf'\\input{{enigmas/0001-freudenthal/{language}/text.tex}}')"
            + "".join(f".replace({old!r}, {new!r})" for old, new in TRANSLATOR[language].items())
        ),
        encoding="utf-8"
    )
    os.system(f'scp -r ../public/Introduction/{language}/README.md README.md')

    os.system(f'rm enigmas/0001-freudenthal/{language}/solution.pdf')
    os.system(f'rm enigmas/0001-freudenthal/{language}/text.md')
    os.system(f'rm enigmas/0001-freudenthal/{language}/tags.txt')

    # Blank out the date in \mysection for the template (keep the real date
    # in the actual enigma, only the zipped copy should be empty).
    template_text_path = Path(f"enigmas/0001-freudenthal/{language}/text.tex")
    original_text_content = template_text_path.read_text(encoding="utf-8")
    template_text_path.write_text(
        update_mysection_date(original_text_content, ""), encoding="utf-8"
    )

    to_include = [
        Path("solution.tex"),
        Path(f"enigmas/0001-freudenthal/{language}"),
        Path("enigmas/0001-freudenthal/1.py"),
        Path("enigmas/0001-freudenthal/2a.py"),
        Path("enigmas/0001-freudenthal/2b.py"),
        Path("enigmas/0001-freudenthal/image.png"),
        Path("enigmas/0001-freudenthal/sources.bib"),
        Path("README.md"),
    ]
    with zipfile.ZipFile(template_zip, "w", zipfile.ZIP_DEFLATED) as zipf:
        for path in to_include:
            if path.is_dir():
                for file in path.rglob("*"):
                    zipf.write(file)
            elif path.is_file():
                if path.name=='solution.tex':
                    zipf.write(path, 'main.tex')
                elif path.name=="README.md":
                    zipf.write(path, "README.md")
                else:
                    zipf.write(path)

    # Restore the real date now that the zip is built.
    template_text_path.write_text(original_text_content, encoding="utf-8")

    os.system(f"rm solution.tex")
    os.system(f"rm README.md")

    os.system(f"scp template.zip ../public/Introduction/{language}/template.zip")
    os.system(f"rm template.zip")

if __name__ == "__main__":
    gitignored_pdfs = update_gitignore_from_json()
    parser = argparse.ArgumentParser()
    parser.add_argument("-e", "--enigma", nargs="+", help="Run only one enigma (folder name)")
    parser.add_argument("-p", "--push_only", action="store_true")
    args = parser.parse_args()
    if not args.push_only:
        zip_path = Path("enigmath.zip")
        if zip_path.exists():
            with zipfile.ZipFile(zip_path, 'r') as z:
                z.extract('main.tex', '.')
                z.extractall('.', [m for m in z.namelist() if m.startswith('enigmas')])

        for item in os.listdir("../public/enigmas"):
            src_path = os.path.join("../public/enigmas", item)
            dst_path = os.path.join("enigmas", item)
            copytree_no_overwrite(src_path, dst_path)

        date_map = load_published_dates()

        main('fr', args.enigma, date_map)
        main('en', args.enigma, date_map)
        shutil.copytree("enigmas", "../public/enigmas", dirs_exist_ok=True)

        template('fr')
        template('en')
        os.system(f"rm enigmath.zip")
        os.system(f"rm -r enigmas")

    token = Path('token.txt').read_text()
    untrack_cmds = " && ".join(
        f'git rm --cached --ignore-unmatch "{pattern}"' for pattern in gitignored_pdfs
    )
    untrack_cmds = f"{untrack_cmds} && " if untrack_cmds else ""

    os.system(
        f'git config --global user.name "p2perrault" && '
        f'git config --global user.email "p2perrault@gmail.com" && '
        f'cd .. && git init . && git branch -M main && '
        f'{untrack_cmds}'
        f'git add . && git commit -m "Initial commit: enigmas processing + tags.txt" && '
        f'git push --force https://{token}@github.com/p2perrault/enigmath.git'
    )