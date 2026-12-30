"""
Les meubles : ce qui habille une pièce (niveaux.room), en gros pixels.

    porte(), fenetre()          des cadres percés : on voit le dehors à travers
    poste()                     le bureau du professeur, vu de face, avec ses affaires : il se tient derrière
    plante()                    une plante verte dans son pot
    on_floor(plante())          le même, posé parmi les personnages, avec son ombre

Chaque fonction rend un Art ; un pixel du dessin fait trois cases.
"""
from __future__ import annotations

import numpy as np

from manimlib.mobject.mobject import Group

from .. import theme
from ..atelier import Art
from ..sprites import Tiles

__all__ = ["MEUBLES", "TROUS", "porte", "fenetre", "plante", "on_floor", "poste", "bureau", "papiers", "pomme"]


def porte(w: int = 30, h: int = 37, paint="wood") -> Art:
    """L'encadrement d'une porte ouverte : w × h pixels de passage, par où l'on voit le dehors."""
    a = Art(w + 8, h + 5)
    a.rect(1, 1, w + 7, h + 5, paint).fill(a.in_rect(4, 5, w + 4, h + 5), None)
    a.rect(0, 0, w + 8, 3, paint, edge=True)                          # la corniche
    a.tint(a.in_rect(4, 3, w + 4, 5), "#96501A")
    for x in (2, w + 5):                                              # une rainure le long des montants
        a.tint(a.in_rect(x, 6, x + 1, h + 4), "#8E4012")
    return a


def fenetre(w: int = 33, h: int = 25, paint="white") -> Art:
    """Une fenêtre à quatre carreaux, percée, avec son appui."""
    a = Art(w + 4, h + 3)
    a.rect(2, 0, w + 2, h, paint)
    half = (w - 5) // 2
    for x in (4, 5 + half):
        for y0, y1 in ((2, 2 + h // 3 - 1), (2 + h // 3, h - 2)):
            a.fill(a.in_rect(x, y0, x + half, y1), None)
    a.rect(0, h, w + 4, h + 3, paint, edge=True)
    return a


def plante() -> Art:
    """Une plante verte dans son pot."""
    a = Art(25, 29)
    leaves = [((12, 20), (3, 14), (0, 7)), ((12, 20), (21, 14), (24, 8)), ((12, 19), (6, 8), (4, 1)), ((12, 19), (18, 8), (20, 2)),
              ((12, 20), (12, 8), (12, 0))]
    for k, (foot, bend, tip) in enumerate(leaves):
        foot, bend, tip = (np.array(p, dtype=float) for p in (foot, bend, tip))
        t = np.linspace(0, 1, 9)[:, None]
        spine = (1 - t) ** 2 * foot + 2 * t * (1 - t) * bend + t ** 2 * tip
        away = np.array([-(tip - foot)[1], (tip - foot)[0]]) / np.hypot(*(tip - foot))
        wide = 2.7 * np.sin(np.pi * t ** 0.8)
        a.poly(np.concatenate([spine + away * wide, (spine - away * wide)[::-1]]), "forest" if k < 2 else "green", edge=True)
        a.fill(a.in_line(spine[1:-2], 0.8), "#0C8A34" if k > 1 else "#04702F", rim=0)
    a.poly([(6, 21), (19, 21), (17, 29), (8, 29)], "brick", edge=True).rect(5, 19, 20, 22, "brick", edge=True)
    return a


def on_floor(art: Art, foot: int | None = None) -> Group:
    """Un meuble posé parmi les personnages, avec son ombre sur le parquet (celle du niveau). `foot` : la moitié de son pied, en cases."""
    dark, soft = theme.shade
    wide = foot or 3 * art.w // 2
    return Group(Tiles([(-wide - 9, -3, wide + 9, 4, dark), (-wide, -6, wide, -3, soft)]), art.stamp())


def poste(w: int = 36) -> Art:
    """Le bureau du professeur, avec ses affaires."""
    a = bureau(w).grown(0, 6, 0, 0)
    return a.paste(papiers(), 1, 2, edge=True).paste(pomme(), w - 8, 3, edge=True)


def bureau(w: int = 32, paint="darkwood") -> Art:
    """Un bureau vu de face, un peu d'en haut : son plateau, puis son panneau à moulures."""
    a = Art(w, 15)
    a.rect(1, 5, w - 1, 15, paint)
    n = 3
    step = (w - 4) / n
    for k in range(n):                                                 # trois panneaux en creux
        x0, x1 = round(2 + k * step) + 1, round(2 + (k + 1) * step) - 1
        a.tint(a.in_rect(x0, 7, x1, 13), "#5E2C12").tint(a.in_rect(x0 + 1, 8, x1, 13), "#96562A")
        a.tint(a.in_rect(x0 + 1, 8, x1 - 1, 12), "#7A3F1C")
    a.rect(0, 0, w, 5, "leather", edge=True)
    a.tint(a.in_rect(0, 3, w, 4), "#6E3E18").tint(a.in_rect(0, 4, w, 5), "#4C280E")
    return a


def papiers() -> Art:
    """Une pile de feuilles, vue un peu d'en haut : celle du dessus, puis la tranche."""
    a = Art(10, 7)
    a.poly([(2, 0), (10, 0), (8, 4), (0, 4)], "#FFFFFF", rim=0)
    a.tint(a.in_rect(3, 1, 8, 2), "#9DB0C6").tint(a.in_rect(2, 2, 6, 3), "#9DB0C6")
    return a.rect(0, 4, 8, 7, "#FFFFFF", rim=0).tint(a.in_rect(0, 4, 8, 5), "#C6D4E4").tint(a.in_rect(0, 6, 8, 7), "#C6D4E4")


def pomme() -> Art:
    """La pomme du professeur."""
    return Art(5, 6).rows(0, 0, """
..tv.
.rrr.
rwrrd
rrrrd
.ddd.
""", dict(t="#6A220C", v="#5CCB1E", r="#FE2620", w="#FFC0A8", d="#B40107"))


MEUBLES = dict(porte=porte, fenetre=fenetre, petite_fenetre=lambda: fenetre(21, 27))             # leur nom dans niveaux.LEVELS
TROUS = dict(porte=(3, 4, 35, 42), fenetre=(3, 1, 34, 24), petite_fenetre=(3, 1, 22, 26))        # l'ouverture à percer dans le mur, derrière le cadre
