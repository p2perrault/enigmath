"""
Un compteur, comme le score d'un vieux jeu : ses chiffres changent d'un coup.

    limit = Counter(100)
    self.play(limit.act(2.0, value=250))
    self.play(limit.wonder())                # le nombre devient « ? »
"""
from __future__ import annotations

from .pixelfont import GAP, glyph_quads, width_of
from .puppet import Act, Puppet, overshoot
from .sprites import Tiles

__all__ = ["Counter"]


class Counter(Puppet):
    """Un nombre entier. Son bord gauche est en x, sa ligne d'écriture en y."""
    channels = dict(
        value=0.0,       # le nombre affiché
        mystery=0.0,     # 1 : un point d'interrogation a pris sa place
    )

    def __init__(self, value: int = 100, **pose):
        self.places = len(str(value))
        super().__init__(value=value, **pose)

    def build(self):
        self.body = self.attach(Tiles(room=12 * max(self.places, 3)))

    def articulate(self, pose):
        text = "?" if pose.mystery > 0.5 else f"{int(pose.value + 1e-6):0{self.places}d}"
        width = sum(width_of(sign) + GAP for sign in text) - GAP
        x = (self.places * (width_of("0") + GAP) - GAP - width) // 2
        quads = []
        for sign in text:
            quads += glyph_quads(sign, x)
            x += width_of(sign) + GAP
        self.body.lay(quads)

    def wonder(self, run_time=0.6) -> Act:
        """Le nombre s'efface devant un point d'interrogation."""
        return self.act(run_time, mystery=[(1, 1, overshoot)])
