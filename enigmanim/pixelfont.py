"""
L'écriture : chaque signe est dessiné case par case, sans LaTeX.

    write(r"x + y \\le 100")                une formule, en un seul objet (Tiles)
    write(r"\\min_\\sigma E[C]", 50)        en petits signes, sous 60 ; deux fois plus grands dès 110
    write(column("x = ?", "y = ?"))        plusieurs lignes
    flat_brace(120)                        une accolade couchée, de 120 cases de large
    letter("P")                            la grosse lettre d'un personnage ; small_letter("a") : celle d'un enfant

x, y, ×, +, ! et ? sont ceux de l'image modèle de l'énigme 1, à la case près. Les autres signes suivent :
des traits debout de quatre cases, des traits couchés de deux ou trois (glyphes.py). S'il en manque un, `write` le dit : on
l'ajoute à GLYPHS, ici, ou dans glyphes.py.

La formule est donnée en LaTeX ; ce module en fait lui-même la mise en page : lettres, chiffres, indices et
exposants, \\tfrac, \\binom, \\overset, \\left...\\right, les mots droits (\\max, \\mathrm{km}), les flèches, les
lignes d'un \\begin{array}...\\end{array}. Un texte se recolore en entier (`set_fill`) ou signe par signe :
`texte[0].set_fill(COLORS["green"])`.
"""
from __future__ import annotations

import re
from typing import NamedTuple

from manimlib.mobject.mobject import Mobject

from .glyphes import FINS, GROS
from .sprites import Tiles
from .theme import INK, PIXEL

__all__ = ["write", "column", "pixel_write", "flat_brace", "letter", "small_letter", "PixelText"]

LINE = 26                    # d'une ligne à la suivante, en cases
GAP = 3                      # entre deux signes
AXIS = 6                     # la hauteur du bas d'un trait de fraction


def _fine(up: int, *rows: str):
    """Un signe dessiné à la case près. `up` : le nombre de rangs au-dessus de la ligne d'écriture."""
    return tuple(rows), up


def _double(up: int, *rows: str):
    """Un signe dessiné en carrés de deux cases sur deux."""
    return tuple("".join(2 * c for c in row) for row in rows for _ in range(2)), up


def _unpack(code: str):
    up, rows = code.split("|")
    return int(up), rows.split("/")


# Les signes de l'image modèle, puis ceux qui lui ressemblent
GLYPHS: dict[str, tuple[tuple[str, ...], int]] = {
    "x": _fine(13,
               "..#####...#####",
               "..#####...#####",
               "#######...#####",
               "##...##########",
               ".....######....",
               ".....#####.....",
               "....######.....",
               "....#####......",
               "....#####......",
               "#########...###",
               "#####...#######",
               "#####...#####..",
               "#####...#####.."),
    "y": _fine(13,
               ".#####....####",
               ".#####....####",
               "######....####",
               ".#####....####",
               ".####....####.",
               ".####....####.",
               ".####....####.",
               ".####...####..",
               ".####...####..",
               "...#########..",
               "...#########..",
               "........####..",
               "........####..",
               "##.....####...",
               "##.....####...",
               ".#######......",
               ".#######......"),
    "×": _fine(13,
               "###.....###",
               "###.....###",
               "###.....###",
               "..###.###..",
               "...#####...",
               "....###....",
               "...#####...",
               "..###.###..",
               "###.....###",
               "###.....###",
               "###.....###"),
    "+": _fine(14, *(["....." + "###" + "....."] * 5 + ["#############"] * 3 + ["....." + "###" + "....."] * 5)),
    "-": _fine(9, *["#############"] * 3),
    "=": _fine(12, *(["#############"] * 3 + ["............."] * 4 + ["#############"] * 3)),
    "≠": _fine(15, *([".........###.", ".........###.", "........###.."] + ["#############"] * 3 + ["......###....", "......###....",
               ".....###.....", ".....###....."] + ["#############"] * 3 + ["..###........", ".###.........", ".###........."])),
    "±": _fine(16, *([".....###....."] * 4 + ["#############"] * 3 + [".....###....."] * 4 + ["............."] * 2 + ["#############"] * 3)),
    "!": _fine(19, *(["#####"] * 9 + [".###."] * 4 + ["....."] * 2 + [".###."] * 4)),
    "‼": _fine(17, *(["#####.....#####"] * 7 + [".####.....####."] * 4 + ["..............."] * 2 + [".####.....####."] * 4)),
    "?": _fine(19,
               "..########..",
               "..########..",
               "############",
               "####....####",
               "####....####",
               "####....####",
               "........####",
               "......######",
               "......####..",
               "....######..",
               "....####....",
               "....####....",
               "....####....",
               "............",
               "............",
               "....####....",
               "....####....",
               "....####....",
               "....####...."),
    ",": _fine(3, "####", "####", ".###", ".##.", "##.."),
    ".": _fine(4, "####", "####", "####", "####"),
    "0": _double(18, ".####.", "##..##", "##..##", "##..##", "##..##", "##..##", "##..##", "##..##", ".####."),
    "1": _double(18, "..##..", ".###..", "####..", "..##..", "..##..", "..##..", "..##..", "..##..", "######"),
    "2": _double(18, ".####.", "##..##", "....##", "....##", "...##.", "..##..", ".##...", "##....", "######"),
    "3": _double(18, ".####.", "##..##", "....##", "....##", "..###.", "....##", "....##", "##..##", ".####."),
    "4": _double(18, "....##", "...###", "..####", ".##.##", "##..##", "######", "....##", "....##", "....##"),
    "5": _double(18, "######", "##....", "##....", "#####.", "....##", "....##", "....##", "##..##", ".####."),
    "6": _double(18, "..###.", ".##...", "##....", "#####.", "##..##", "##..##", "##..##", "##..##", ".####."),
    "7": _double(18, "######", "....##", "....##", "...##.", "...##.", "..##..", "..##..", "..##..", "..##.."),
    "8": _double(18, ".####.", "##..##", "##..##", "##..##", ".####.", "##..##", "##..##", "##..##", ".####."),
    "9": _double(18, ".####.", "##..##", "##..##", "##..##", ".#####", "....##", "....##", "...##.", ".###.."),
    "(": _double(19, "..##", ".##.", ".##.", "##..", "##..", "##..", "##..", "##..", ".##.", ".##.", "..##"),
    ")": _double(19, "##..", ".##.", ".##.", "..##", "..##", "..##", "..##", "..##", ".##.", ".##.", "##.."),
    ">": _double(12, "##....", ".###..", "...###", ".###..", "##...."),
    "<": _double(12, "....##", "..###.", "###...", "..###.", "....##"),
    "≥": _double(14, "##....", ".###..", "...###", ".###..", "##....", "......", "######"),
    "≤": _double(14, "....##", "..###.", "###...", "..###.", "....##", "......", "######"),
    "∈": _double(14, ".#####", "##....", "##....", "#####.", "##....", "##....", ".#####"),
    "ℕ": _double(18, "###.....##", "#.##....##", "#.#.#...##", "#.#..#..##", "#.#...#.##", "#.#....###", "#.#.....##",
                 "#.#.....##", "###.....##"),
    "²": _double(21, "###.", "...#", ".##.", "#...", "####"),
}
for _name, _code in GROS.items():
    if _name not in GLYPHS:
        _up, _rows = _unpack(_code)
        # posés sur la ligne d'écriture, sauf ce qui descend dessous ; les signes hauts dépassent d'une case en bas
        GLYPHS[_name] = _double(2 * _up + (1 if _name in "[]{}⌊⌋|/" else 0), *_rows)

GLYPHS["≜"] = _fine(23, *([".....###.....", ".....###.....", "....##.##....", "...##...##...", "...##...##...", "..#########..", "..#########..",
                           ".............", ".............", ".............", "............."] + list(GLYPHS["="][0])))
SMALL: dict[str, tuple[tuple[str, ...], int]] = {}
for _name, _code in FINS.items():
    _up, _rows = _unpack(_code)
    SMALL[_name] = _fine(_up, *_rows)
for _name in ("■", "▶", "♥", "•", "↻", "‼", "²", "$", ";", "≜", "ℤ", "∧"):          # ceux qui n'ont pas de petite version
    if _name in GLYPHS:
        SMALL.setdefault(_name, GLYPHS[_name])


# --------------------------------------------------------------- les flèches, dessinées à la longueur voulue

def _arrow(length: int, double: bool = False, left: bool = False, bar: bool = False, struck: bool = False, fine: bool = False):
    """Une flèche de `length` cases : deux traits pour ⇒, une barre au départ pour ↦, une pointe à gauche pour ↔."""
    half = (6 if double else 4) if fine else (8 if double else 6)
    thick = 3 if fine else 4
    rows = [["."] * length for _ in range(2 * half + 1)]
    shafts = ((-2, 2) if fine else (-3, 3)) if double else (0,)
    first, last = 2 if left else 0, length - 3
    for s in shafts:
        for r in ((s, s + 1) if fine and s <= 0 else (s - 1, s)) if fine else (s - 1, s, s + 1):
            for c in range(first + (abs(r) if left else 0), last - abs(r) + (2 if double else 0)):
                rows[half + r][c] = "#"
    for r in range(-half, half + 1):
        d = abs(r) if fine else 2 * ((abs(r) + 1) // 2)       # des marches de deux cases
        for c in range(length - thick - d, length - d):
            if 0 <= c < length:
                rows[half + r][c] = "#"
                if left:
                    rows[half + r][length - 1 - c] = "#"
    if bar:
        for r in range(-half + 1, half):
            rows[half + r][0:2 if fine else 3] = "##" if fine else "###"
    if struck:
        middle = length // 2
        for r in range(-half - 1, half + 2):
            c = middle - r // 2
            if 0 <= half + r < len(rows):
                rows[half + r][c - 1:c + 2] = "###"
    return tuple("".join(row) for row in rows), (5 if fine else 8) + half


ARROWS = {
    "→": dict(length=21), "⟶": dict(length=30), "⇒": dict(length=22, double=True), "⟹": dict(length=32, double=True),
    "↦": dict(length=22, bar=True), "⟼": dict(length=32, bar=True), "↔": dict(length=26, left=True),
    "↮": dict(length=26, left=True, struck=True), "⟷": dict(length=34, left=True), "⟺": dict(length=36, double=True, left=True),
}
for _name, _options in ARROWS.items():
    GLYPHS[_name] = _arrow(**_options)
    SMALL[_name] = _arrow(**{**_options, "length": 2 * _options["length"] // 3}, fine=True)

# L'air de chaque côté des opérateurs, en cases
AIR = {"+": 6, "×": 7, "-": 6, "=": 7, ">": 7, "<": 7, "≥": 7, "≤": 7, "∈": 8, "≠": 7, "±": 5, "∩": 6, "≈": 7, "∼": 7, "·": 5,
       ":": 5, "/": 4, "|": 5, "∝": 7, "≜": 7, "∧": 7, **{name: 8 for name in ARROWS}}
COMMANDS = {
    r"\times": "×", r"\le": "≤", r"\leq": "≤", r"\ge": "≥", r"\geq": "≥", r"\in": "∈", r"\neq": "≠", r"\ne": "≠", r"\pm": "±",
    r"\cap": "∩", r"\approx": "≈", r"\sim": "∼", r"\cdot": "·", r"\propto": "∝", r"\infty": "∞", r"\exists": "∃", r"\forall": "∀",
    r"\varnothing": "∅", r"\emptyset": "∅", r"\aleph": "ℵ", r"\ell": "ℓ", r"\sigma": "σ", r"\Sigma": "Σ", r"\sum": "Σ",
    r"\checkmark": "✓", r"\crossmark": "✗", r"\bigstar": "★", r"\blacksquare": "■", r"\blacktriangleright": "▶", r"\heartsuit": "♥", r"\bullet": "•",
    r"\circlearrowleft": "↻", r"\lfloor": "⌊", r"\rfloor": "⌋", r"\{": "{", r"\}": "}", r"\lbrace": "{", r"\rbrace": "}",
    r"\#": "#", r"\$": "$", r"\mid": "|", r"\prime": "'",
    r"\to": "→", r"\rightarrow": "→", r"\longrightarrow": "⟶", r"\Rightarrow": "⇒", r"\Longrightarrow": "⟹", r"\mapsto": "↦",
    r"\longmapsto": "⟼", r"\leftrightarrow": "↔", r"\longleftrightarrow": "⟷", r"\iff": "⟺", r"\triangleq": "≜", r"\wedge": "∧",
}
WORDS = {r"\max": "max", r"\min": "min", r"\log": "log", r"\gcd": "gcd"}
SPACES = {r"\,": 2, r"\;": 5, r"\:": 4, r"\quad": 14, "~": 5, r"\ ": 6, r"\!": 0}
DOTS = {r"\cdots": ("mid", 3), r"\dots": ("low", 3), r"\ldots": ("low", 3), r"\vdots": ("tall", 3), r"\ddots": ("slope", 3)}
GREEN = {"✓": "#0FA03A", "✗": "#E0202A"}                   # les signes qui ont leur couleur

# La grosse lettre d'un personnage : largeur, hauteur, décalage, puis des rectangles (rang du haut, rang du bas,
# colonne de gauche, colonne de droite). P et S sont ceux de l'image modèle ; les autres ont la même graisse :
# des montants de sept cases, des barres de quatre, des coins coupés.
LETTERS = {
    "P": (20, 26, 2, [(0, 3, 0, 17), (3, 4, 0, 20), (4, 10, 0, 7), (4, 10, 14, 20), (10, 12, 0, 20), (12, 15, 0, 17),
                      (15, 26, 0, 7)]),
    "S": (22, 26, 0, [(0, 3, 4, 18), (3, 4, 0, 22), (4, 7, 0, 7), (4, 7, 16, 22), (7, 11, 0, 7), (11, 12, 0, 18),
                       (12, 14, 4, 18), (14, 15, 4, 22), (15, 19, 15, 22), (19, 22, 0, 5), (19, 22, 15, 22),
                       (22, 23, 0, 22), (23, 26, 4, 18)]),
}


def _heavy(width: int, *bands) -> tuple:
    """Une lettre par bandes : (rang du haut, rang du bas, colonnes...), les colonnes deux par deux."""
    return width, 26, 0, [(top, low, a, b) for top, low, *cols in bands for a, b in zip(cols[::2], cols[1::2])]


LETTERS.update({
    "A": _heavy(22, (0, 3, 4, 18), (3, 11, 0, 7, 15, 22), (3, 4, 7, 15), (11, 15, 0, 22), (15, 26, 0, 7, 15, 22)),
    "B": _heavy(21, (0, 3, 0, 17), (3, 4, 0, 21), (4, 10, 0, 7, 14, 21), (10, 11, 0, 20), (11, 14, 0, 18), (14, 15, 0, 21),
                (15, 22, 0, 7, 14, 21), (22, 23, 0, 21), (23, 26, 0, 17)),
    "C": _heavy(21, (0, 3, 4, 17), (3, 4, 0, 21), (4, 8, 0, 7, 14, 21), (8, 18, 0, 7), (18, 22, 0, 7, 14, 21), (22, 23, 0, 21),
                (23, 26, 4, 17)),
    "D": _heavy(21, (0, 3, 0, 17), (3, 4, 0, 21), (4, 22, 0, 7, 14, 21), (22, 23, 0, 21), (23, 26, 0, 17)),
    "E": _heavy(19, (0, 4, 0, 19), (4, 11, 0, 7), (11, 15, 0, 16), (15, 22, 0, 7), (22, 26, 0, 19)),
    "F": _heavy(19, (0, 4, 0, 19), (4, 11, 0, 7), (11, 15, 0, 16), (15, 26, 0, 7)),
    "G": _heavy(22, (0, 3, 4, 18), (3, 4, 0, 22), (4, 7, 0, 7, 15, 22), (7, 12, 0, 7), (12, 16, 0, 7, 11, 22), (16, 22, 0, 7, 15, 22),
                (22, 23, 0, 22), (23, 26, 4, 18)),
    "H": _heavy(22, (0, 11, 0, 7, 15, 22), (11, 15, 0, 22), (15, 26, 0, 7, 15, 22)),
    "I": _heavy(17, (0, 4, 0, 17), (4, 22, 5, 12), (22, 26, 0, 17)),
    "K": _heavy(22, (0, 5, 0, 7, 15, 22), (5, 9, 0, 7, 11, 19), (9, 16, 0, 15), (16, 20, 0, 7, 10, 18), (20, 26, 0, 7, 14, 22)),
    "L": _heavy(19, (0, 22, 0, 7), (22, 26, 0, 19)),
    "M": _heavy(26, (0, 4, 0, 8, 18, 26), (4, 8, 0, 11, 15, 26), (8, 12, 0, 7, 8, 18, 19, 26), (12, 15, 0, 7, 11, 15, 19, 26),
                (15, 26, 0, 7, 19, 26)),
    "N": _heavy(22, (0, 4, 0, 8, 15, 22), (4, 9, 0, 11, 15, 22), (9, 14, 0, 14, 15, 22), (14, 18, 0, 7, 9, 22), (18, 22, 0, 7, 12, 22),
                (22, 26, 0, 7, 15, 22)),
    "O": _heavy(22, (0, 3, 4, 18), (3, 4, 0, 22), (4, 22, 0, 7, 15, 22), (22, 23, 0, 22), (23, 26, 4, 18)),
    "Q": _heavy(22, (0, 3, 4, 18), (3, 4, 0, 22), (4, 15, 0, 7, 15, 22), (15, 18, 0, 7, 10, 22), (18, 22, 0, 7, 12, 20),
                (22, 23, 0, 19), (23, 26, 4, 22)),
    "R": _heavy(22, (0, 3, 0, 18), (3, 4, 0, 22), (4, 10, 0, 7, 15, 22), (10, 11, 0, 22), (11, 15, 0, 18), (15, 19, 0, 7, 10, 18),
                (19, 23, 0, 7, 13, 20), (23, 26, 0, 7, 15, 22)),
    "T": _heavy(21, (0, 4, 0, 21), (4, 26, 7, 14)),
    "U": _heavy(22, (0, 22, 0, 7, 15, 22), (22, 23, 0, 22), (23, 26, 4, 18)),
    "V": _heavy(22, (0, 13, 0, 7, 15, 22), (13, 18, 2, 9, 13, 20), (18, 22, 4, 18), (22, 26, 7, 15)),
    "0": _heavy(20, (0, 3, 3, 17), (3, 4, 0, 20), (4, 22, 0, 7, 13, 20), (22, 23, 0, 20), (23, 26, 3, 17)),
    "1": _heavy(17, (0, 4, 6, 12), (4, 8, 1, 12), (8, 22, 5, 12), (22, 26, 0, 17)),
    "2": _heavy(20, (0, 3, 3, 17), (3, 4, 0, 20), (4, 8, 0, 7, 13, 20), (8, 11, 13, 20), (11, 15, 9, 18), (15, 19, 4, 13),
                (19, 22, 0, 9), (22, 26, 0, 20)),
    "3": _heavy(20, (0, 3, 3, 17), (3, 4, 0, 20), (4, 7, 0, 6, 13, 20), (7, 11, 13, 20), (11, 15, 6, 17), (15, 19, 13, 20),
                (19, 22, 0, 6, 13, 20), (22, 23, 0, 20), (23, 26, 3, 17)),
    "4": _heavy(21, (0, 12, 0, 7, 11, 18), (12, 16, 0, 21), (16, 26, 11, 18)),
    "5": _heavy(20, (0, 4, 0, 20), (4, 10, 0, 7), (10, 13, 0, 17), (13, 14, 0, 20), (14, 19, 13, 20), (19, 22, 0, 6, 13, 20),
                (22, 23, 0, 20), (23, 26, 3, 17)),
    "6": _heavy(20, (0, 3, 4, 18), (3, 4, 0, 18), (4, 10, 0, 7), (10, 13, 0, 17), (13, 14, 0, 20), (14, 22, 0, 7, 13, 20),
                (22, 23, 0, 20), (23, 26, 3, 17)),
    "7": _heavy(20, (0, 4, 0, 20), (4, 9, 13, 20), (9, 14, 10, 17), (14, 26, 7, 14)),
    "8": _heavy(20, (0, 3, 3, 17), (3, 4, 0, 20), (4, 10, 0, 7, 13, 20), (10, 11, 0, 20), (11, 14, 3, 17), (14, 15, 0, 20),
                (15, 22, 0, 7, 13, 20), (22, 23, 0, 20), (23, 26, 3, 17)),
    "9": _heavy(20, (0, 3, 3, 17), (3, 4, 0, 20), (4, 12, 0, 7, 13, 20), (12, 13, 0, 20), (13, 16, 3, 20), (16, 22, 13, 20),
                (22, 23, 2, 20), (23, 26, 2, 16)),
})


# --------------------------------------------------------------- lire la formule

def _split(content: str) -> list[str]:
    """Le LaTeX en morceaux : commandes, accolades, caractères."""
    return re.findall(r"\\[A-Za-z]+\*?|\\.|[^\s]", content)


class _Reader:
    """Lit une formule et la range en nœuds : ("sign", nom), ("space", cases), ("frac", haut, bas)..."""

    def __init__(self, content: str):
        content = content.replace("!!", "‼").replace(r"\mathbb{N}^2", "ℕ²").replace(r"\mathbb{N}^{2}", "ℕ²")
        self.bits, self.i = _split(content), 0

    def peek(self):
        return self.bits[self.i] if self.i < len(self.bits) else None

    def take(self):
        self.i += 1
        return self.bits[self.i - 1]

    def group(self) -> list:
        """Un groupe {...}, ou le signe suivant seul."""
        if self.peek() == "{":
            self.take()
            nodes = self.read("}")
            self.take()
            return nodes
        return [self.node()]

    def read(self, *until) -> list:
        nodes = []
        while self.peek() is not None and self.peek() not in until:
            if self.peek() in "_^" and nodes:
                kind = "sub" if self.take() == "_" else "sup"
                script = self.group()
                base = nodes.pop()
                if base[0] == "script":
                    base[1][kind] = script
                    nodes.append(base)
                else:
                    nodes.append(("script", {kind: script}, base))
                continue
            node = self.node()
            if node is not None:
                nodes.append(node)
        return nodes

    def raw(self) -> str:
        """Le texte brut d'un groupe {...}."""
        self.take()
        out = ""
        while self.peek() != "}":
            out += self.take()
        self.take()
        return out

    def node(self):
        bit = self.take()
        if bit in SPACES:
            return "space", SPACES[bit]
        if bit in WORDS:
            return "word", WORDS[bit]
        if bit in DOTS:
            return "dots", DOTS[bit]
        if bit in (r"\mathrm", r"\text", r"\mathsf"):
            return "word", self.raw()
        if bit == r"\mathbb":
            return "sign", {"N": "ℕ", "P": "ℙ", "E": "𝔼", "Z": "ℤ"}[self.raw()]
        if bit == r"\begin":                              # une matrice entre crochets
            assert self.raw() == "bmatrix"
            lines, line = [], []
            while True:
                line.append(self.read("&", r"\\", r"\end"))
                end = self.take()
                if end != "&":
                    lines.append(line)
                    line = []
                if end == r"\end":
                    self.raw()
                    return "matrix", lines
        if bit == r"\mathbf":
            return "row", _Reader(self.raw()).read()
        if bit in (r"\boldsymbol", r"\bm"):
            return "row", self.group()
        if bit in (r"\frac", r"\tfrac", r"\dfrac"):
            return "frac", self.group(), self.group(), bit != r"\tfrac"
        if bit == r"\binom":
            return "binom", self.group(), self.group()
        if bit == r"\overset":
            return "over", self.group(), self.group()
        if bit == r"\tilde":
            return "over", [("sign", "∼")], self.group()
        if bit in (r"\big", r"\Big", r"\bigl", r"\bigr", r"\mathbin", r"\displaystyle"):
            return self.node()
        if bit == r"\not":
            self.take()
            return "sign", "↮"
        if bit == r"\left":
            left = self.node()[1]
            inner = self.read(r"\right")
            self.take()
            return "fence", left, inner, self.node()[1]
        if bit == "{":
            nodes = self.read("}")
            self.take()
            return "row", nodes
        if bit.startswith("\\"):
            return "sign", COMMANDS[bit]
        return "sign", bit


# --------------------------------------------------------------- mettre en page

class _Ink(NamedTuple):
    """Un signe posé : ses rectangles, comptés depuis le début de la ligne d'écriture (y vers le haut)."""
    quads: list
    top: int
    low: int


class _Row:
    """Une ligne qu'on remplit de gauche à droite."""

    def __init__(self, fine: bool):
        self.fine, self.x, self.air, self.any = fine, 0, 0, False
        self.inks: list[_Ink] = []

    def room(self, air: int):
        """L'espace avant ce qui vient : le plus grand de l'air du signe d'avant et du sien."""
        if self.any:
            self.x += max(self.air, air, 2 if self.fine else GAP)
        self.air, self.any = air, True

    def put(self, char: str, dy: int = 0):
        rows, up = (SMALL if self.fine else GLYPHS)[char]
        color = GREEN.get(char, INK)
        quads = [(self.x + a, dy + up - r1, self.x + b, dy + up - r0, color) for r0, r1, a, b in _runs(rows)]
        self.inks.append(_Ink(quads, dy + up, dy + up - len(rows)))
        self.x += len(rows[0])

    def paste(self, inks, dx: int, dy: int):
        self.inks += [_Ink(_shifted(ink.quads, dx, dy), ink.top + dy, ink.low + dy) for ink in inks]

    def add(self, quads):
        self.inks.append(_Ink(quads, max(q[3] for q in quads), min(q[1] for q in quads)))


def _shifted(quads, dx, dy):
    return [(x0 + dx, y0 + dy, x1 + dx, y1 + dy, c) for x0, y0, x1, y1, c in quads]


def _row(nodes, fine: bool, commas: bool = False, script: bool = False) -> _Row:
    """Met une suite de nœuds sur une ligne ; dans un indice ou un exposant (`script`), presque pas d'air autour de = et +."""
    row = _Row(fine)
    scale = 0.25 if script else 0.7 if fine else 1.0
    for i, node in enumerate(nodes):
        kind = node[0]
        if kind == "space":
            row.x += round(scale * node[1])
        elif kind == "sign":
            char = node[1]
            air = round(scale * AIR.get(char, 0))
            row.room(air)
            row.put(char)
            if char == "," and commas:
                row.x += round(scale * 4)
        elif kind == "word":
            before = nodes[i - 1] if i else None
            opened = before is None or before[0] == "space" or before[0] == "sign" and before[1] in "([{⌊|"
            row.room(round(scale * 5) if node[1] in WORDS.values() and not opened else 0)      # log, max : un peu d'air devant
            for k, c in enumerate(node[1]):
                if c == " ":
                    row.x += round(scale * 6)
                    continue
                row.x += (2 if k else 0)
                row.put("r:" + c if c.isalpha() else c)
            row.air = round(scale * 5) if node[1] in WORDS.values() else 0
        elif kind == "dots":
            how, n = node[1]
            row.room(round(scale * (5 if how == "mid" else 3)))
            side, step = (3, 7) if fine else (4, 9)
            if how in ("tall", "slope"):                  # debout, ou en diagonale
                lean = step if how == "slope" else 0
                quads = [(row.x + lean * i, 8 - side // 2 - step * (i - 1), row.x + lean * i + side, 8 - side // 2 + side - step * (i - 1), INK)
                         for i in range(n)]
                row.add(quads)
                row.x += side + lean * (n - 1)
            else:
                y = (4 if fine else 6) if how == "mid" else 0
                row.add([(row.x + step * i, y, row.x + step * i + side, y + side, INK) for i in range(n)])
                row.x += step * (n - 1) + side
        else:
            part = _box(node, fine)
            row.room(part.around)
            row.paste(part.inks, row.x, 0)
            row.x += part.x
    return row


def _box(node, fine: bool) -> _Row:
    """Un morceau composé : fraction, indices, binôme, parenthèses hautes..."""
    kind = node[0]
    out = _Row(fine)
    out.around = 0
    if kind == "row":
        out = _row(node[1], fine)
        out.around = 0
    elif kind == "script":
        base = _row([node[2]], fine)
        out.paste(base.inks, 0, 0)
        tall = max(ink.top for ink in base.inks)
        out.x = base.x + 1
        ends = [out.x]
        for name, script in node[1].items():
            small = _row(script, True, script=True)
            top, low = max(i.top for i in small.inks), min(i.low for i in small.inks)
            if name == "sup":
                dy = max(tall - 9, (6 if fine else 9)) - min(low, 0)
            else:
                dy = -max(3 if fine else 5, top - (7 if fine else 9))
                if "sup" in node[1]:
                    dy -= 1
            out.paste(small.inks, out.x, dy)
            ends.append(out.x + small.x)
        out.x = max(ends)
        out.around = round((0.7 if fine else 1) * AIR.get(node[2][1], 0)) if node[2][0] == "sign" else 0
    elif kind in ("frac", "binom"):
        big = kind == "frac" and node[3] and not fine
        up, down = (_row(part, not big) for part in node[1:3])
        wide = max(up.x, down.x) + (6 if kind == "frac" else 2)
        bar = AXIS - (2 if fine else 0)
        left = 0
        if kind == "binom":
            left = 9
        out.paste(up.inks, left + (wide - up.x) // 2, bar + 6 - min(0, *(i.low for i in up.inks)))
        out.paste(down.inks, left + (wide - down.x) // 2, bar - 3 - max(i.top for i in down.inks))
        out.x = left + wide
        if kind == "frac":
            out.add([(left, bar, left + wide, bar + 3, INK)])
        else:
            top, low = max(i.top for i in out.inks) + 1, min(i.low for i in out.inks) - 1
            out.add(_fence("(", 0, top, low))
            out.add(_fence(")", left + wide, top, low))
            out.x += 9
        out.around = 4
    elif kind == "over":
        base, small = _row(node[2], fine), _row(node[1], True)
        wide = max(base.x, small.x)
        out.paste(base.inks, (wide - base.x) // 2, 0)
        out.paste(small.inks, (wide - small.x) // 2, max(i.top for i in base.inks) + 3 - min(i.low for i in small.inks))
        out.x = wide
        out.around = AIR.get(node[2][0][1], 0) if node[2][0][0] == "sign" else 0
    elif kind == "matrix":
        cells = [[_row(cell, fine) for cell in line] for line in node[1]]
        across, down = (9, 5) if fine else (13, 7)
        wides = [max(line[k].x for line in cells) for k in range(len(cells[0]))]
        tops = [max(max((i.top for i in cell.inks), default=0) for cell in line) for line in cells]
        lows = [min(min((i.low for i in cell.inks), default=0) for cell in line) for line in cells]
        y, x0 = 0, 10
        for line, top, low in zip(cells, tops, lows):
            y -= top
            x = x0
            for cell, wide in zip(line, wides):
                out.paste(cell.inks, x + (wide - cell.x) // 2, y)
                x += wide + across
            y += low - down
        tall = -y - down
        shift = AXIS + 2 + tall // 2                      # centrée sur l'axe de la formule
        out.inks = [_Ink(_shifted(ink.quads, 0, shift), ink.top + shift, ink.low + shift) for ink in out.inks]
        right = x0 + sum(wides) + across * (len(wides) - 1) + 3
        out.add(_fence("[", 0, shift + 4, shift - tall - 4))
        out.add(_fence("]", right, shift + 4, shift - tall - 4))
        out.x = right + 7
        out.around = 4
    elif kind == "fence":
        inner = _row(node[2], fine)
        top, low = max(i.top for i in inner.inks) + 1, min(i.low for i in inner.inks) - 1
        out.add(_fence(node[1], 0, top, low))
        out.paste(inner.inks, 9, 0)
        out.x = 9 + inner.x + 2
        out.add(_fence(node[3], out.x, top, low))
        out.x += 8
        out.around = 3
    return out


def _fence(char: str, x: int, top: int, low: int) -> list[tuple]:
    """Une parenthèse, un crochet, une partie entière... de la hauteur voulue, large de sept cases."""
    if char in "([⌊":
        side, flip = x, 1
    else:
        side, flip = x + 7, -1
    def put(x0, y0, x1, y1):
        a, b = side + flip * x0, side + flip * x1
        return min(a, b), y0, max(a, b), y1, INK
    if char in "()":
        return [put(0, low + 7, 4, top - 7), put(2, top - 8, 6, top - 3), put(4, top - 4, 7, top),
                put(2, low + 3, 6, low + 8), put(4, low, 7, low + 4)]
    quads = [put(0, low, 4, top)]
    if char in "[]":
        quads.append(put(0, top - 3, 7, top))
    return quads + [put(0, low, 7, low + 3)]


def _runs(rows: tuple[str, ...]):
    """Les cases noires d'un signe, en rectangles (rang du haut, du bas, colonne de gauche, de droite)."""
    open_runs: dict[tuple[int, int], int] = {}
    for r, row in enumerate((*rows, "")):
        here = {(m.start(), m.end()) for m in re.finditer("#+", row)}
        for span in [s for s in open_runs if s not in here]:
            yield open_runs.pop(span), r, *span
        for span in here:
            open_runs.setdefault(span, r)


def glyph_quads(char: str, x: int = 0, baseline: int = 0, color=INK, fine: bool = False) -> list[tuple]:
    """Les rectangles d'un signe, son bord gauche en `x`, posé sur la ligne `baseline` (en cases, y vers le haut)."""
    rows, up = (SMALL if fine else GLYPHS)[char]
    return [(x + a, baseline + up - r1, x + b, baseline + up - r0, color) for r0, r1, a, b in _runs(rows)]


def width_of(char: str) -> int:
    return len(GLYPHS[char][0][0])


def _page(content: str, fine: bool) -> list[_Row]:
    """Toutes les lignes d'une formule."""
    array = re.search(r"\\begin\{array\}\{[^}]*\}(.*)\\end\{array\}", content, re.S)
    lines = re.split(r"\\\\", array.group(1)) if array else [content]
    return [_row(_Reader(line).read(), fine, commas=line.count(",") > 1) for line in lines]


def text_quads(content: str, color=INK, fine: bool = False, center: bool = False):
    """
    Les rectangles d'une formule, signe par signe, centrés sur l'origine en largeur, la dernière ligne
    d'écriture en y = 0 ; puis sa largeur, son haut et son bas, et son nombre de lignes.
    """
    rows = _page(content, fine)
    widest = max(row.x for row in rows)
    tops = [max((ink.top for ink in row.inks), default=0) for row in rows]
    lows = [min((ink.low for ink in row.inks), default=0) for row in rows]
    space, line = (4, 19) if fine else (6, LINE)
    baselines = [0]
    for i in range(len(rows) - 1, 0, -1):                 # de bas en haut
        baselines.insert(0, baselines[0] + max(line, tops[i] - lows[i - 1] + space))
    signs = []
    for row, baseline in zip(rows, baselines):
        left = -(widest // 2) + ((widest - row.x) // 2 if center else 0)
        for ink in row.inks:
            quads = _shifted(ink.quads, left, baseline)
            signs.append([(*q[:4], color) if q[4] == INK else q for q in quads])
    top = max(b + t for b, t in zip(baselines, tops))
    low = min(b + l for b, l in zip(baselines, lows))
    return signs, widest, top, low, len(rows)


class PixelText(Tiles):
    """
    Un écrit en police pixel. `wide`, `top`, `low` : sa taille en cases ; `texte[i]` : son i-ième signe, à recolorer.
    """

    def __init__(self, signs, wide, top, low, lines, zoom: int = 1):
        self.signs = [[tuple(zoom * v for v in q[:4]) + (q[4],) for q in sign] for sign in signs]
        super().__init__([q for sign in self.signs for q in sign])
        self.wide, self.top, self.low, self.lines = zoom * wide, zoom * top, zoom * low, lines

    def _relay(self):
        points, rest = self.get_points().copy(), getattr(self, "rest_points", None)
        self.lay([q for sign in self.signs for q in sign])
        self.set_points(points)
        if rest is not None:
            self.rest_points = rest
        return self

    def __getitem__(self, index) -> "_Signs":
        return _Signs(self, range(len(self.signs))[index])

    def __len__(self):
        return len(self.signs)

    def set_fill(self, color=None, opacity=None, border_width=None, recurse=True):
        if color is not None:
            self.signs = [[(*q[:4], color) for q in sign] for sign in self.signs]
            self._relay()
        return self

    def set_color(self, color, opacity=None, recurse=True):
        return self.set_fill(color)

    def set_stroke(self, *args, **kwargs):
        return self


class _Signs:
    """Un ou plusieurs signes d'un texte : `texte[0].set_fill(vert)`."""

    def __init__(self, text: PixelText, which):
        self.text, self.which = text, [which] if isinstance(which, int) else list(which)

    def set_fill(self, color, opacity=None):
        for i in self.which:
            self.text.signs[i] = [(*q[:4], color) for q in self.text.signs[i]]
        self.text._relay()
        return self

    set_color = set_fill

    def set_stroke(self, *args, **kwargs):
        return self

    def box(self) -> tuple[int, int, int, int]:
        """Le rectangle qui les entoure, en cases, dans le repère du texte."""
        quads = [q for i in self.which for q in self.text.signs[i]]
        return (min(q[0] for q in quads), min(q[1] for q in quads), max(q[2] for q in quads), max(q[3] for q in quads))


def write(content: str | Mobject, size: float = 68) -> Mobject:
    """Une formule LaTeX : en petits signes sous 60, deux fois plus grands dès 110. Un mobject est renvoyé tel quel."""
    if isinstance(content, Mobject):
        return content
    try:
        return pixel_write(content, fine=size < 60, zoom=2 if size >= 110 else 1)
    except KeyError as missing:
        raise ValueError(f"Le signe {missing} manque dans l'écriture en pixels (pixelfont.py) pour : {content}") from None


def column(*lines: str) -> str:
    """Plusieurs lignes l'une sous l'autre : column("x =~?", "y =~?")."""
    return r"\begin{array}{l}" + r" \\ ".join(lines) + r"\end{array}"


def pixel_write(content: str, color=INK, fine: bool = False, zoom: int = 1, center: bool = False) -> PixelText:
    """
    Le texte, en un seul objet centré sur l'origine en largeur, sa (dernière) ligne d'écriture en y = 0.
    `fine` : en petits signes ; `zoom` : agrandi un nombre entier de fois ; `center` : lignes centrées.
    `wide`, `top` et `low` : sa largeur, son haut et son bas, en cases.
    """
    return PixelText(*text_quads(content, color, fine, center), zoom=zoom)


def flat_brace(width: int, color=INK) -> Tiles:
    """Une accolade couchée, la pointe vers le haut, de dix cases de haut : ses bouts sont en y = 0."""
    h = width // 2
    quads = [                                                        # une accolade ouvrante, debout...
        (1, -h + 3, 4, -3, color), (1, 3, 4, h - 3, color),          # les deux montants
        (3, h - 4, 5, h - 1, color), (4, h - 3, 7, h, color),        # le crochet du haut
        (3, -h + 1, 5, -h + 4, color), (4, -h, 7, -h + 3, color),    # celui du bas
        (-1, 1, 2, 4, color), (-1, -4, 2, -1, color), (-3, -2, 0, 2, color),     # la pointe
    ]
    quads = [(y0, -x1, y1, -x0, c) for x0, y0, x1, y1, c in quads]    # ... puis couchée
    low = min(q[1] for q in quads)
    brace = Tiles([(x0, y0 - low, x1, y1 - low, c) for x0, y0, x1, y1, c in quads])
    brace.wide, brace.top, brace.low = width, max(q[3] for q in brace.quads), 0
    return brace


SHORT = (5, 6, 7, 18, 19, 20)                             # les rangs que perd une lettre raccourcie : ses montants y sont droits


def letter(text: str, color="#FEFEFE", short: bool = False) -> list[tuple] | None:
    """
    Les rectangles de la grosse lettre d'un personnage, comptés depuis le bas du milieu de son torse (case 0) :
    y va de 18 à 44. Deux signes se serrent l'un contre l'autre ; « C_1 » : le chiffre en petit, plus bas. None si une
    lettre n'est pas dessinée. `short` : une seule lettre, moins haute et plus basse (de 12 à 32), sous un nœud papillon.
    """
    main, _, index = text.partition("_")
    if not main or any(char not in LETTERS for char in main) or any(char not in GLYPHS for char in index):
        return None
    if len(main) == 1 and not index:
        w, h, shift, parts = LETTERS[main]
        left, top = shift - w // 2, 32 if short else 44
        row = (lambda r: r - sum(s < r for s in SHORT)) if short else lambda r: r
        return [(left + a, top - row(r1), left + b, top - row(r0), color) for r0, r1, a, b in parts]
    wide = sum(LETTERS[char][0] + 3 for char in main) - 3 + sum(width_of(char) + 2 for char in index)
    x, quads = -(wide // 2), []
    for char in main:
        w, h, _, parts = LETTERS[char]
        quads += [(x + a, 44 - r1, x + b, 44 - r0, color) for r0, r1, a, b in parts]
        x += w + 3
    x -= 3
    for char in index:
        x += 2
        quads += glyph_quads(char, x, 15, color)
        x += width_of(char)
    return quads


# Ce qu'on lit sur le torse d'un enfant : une minuscule, ou « ? » ; un caractère par pixel du dessin
LOWER = {
    "a": ".####. ....## .##### ##..## .#####", "b": "##.... ##.... #####. ##..## ##..## ##..## #####.", "c": ".####. ##..## ##.... ##..## .####.",
    "d": "....## ....## .##### ##..## ##..## ##..## .#####", "e": ".####. ##..## ###### ##.... .####.",
    "f": "..#### .##... ###### .##... .##... .##... .##...", "?": ".####. ##..## ....## ..###. ..##.. ...... ..##..",
}


def small_letter(text: str, color="#FEFEFE") -> list[tuple]:
    """Les rectangles de la lettre d'un enfant, comptés comme ceux de `letter` ; sa ligne d'écriture est à la case 11."""
    rows, quads = LOWER[text].split() if text else [], []
    for j, line in enumerate(rows):
        y = 11 + PIXEL * (len(rows) - 1 - j)
        for run in re.finditer("#+", line):
            quads.append((PIXEL * run.start() - 8, y, PIXEL * run.end() - 8, y + PIXEL, color))
    return quads
