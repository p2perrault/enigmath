"""
La rue de l'énigme 8 : le panneau de l'illustration.

    Signpost(x=.., y=..)         x, y : là où son poteau est planté ; panneau.flash() : regardez-le
    kid()                        la tête d'un enfant, pour une bulle
"""
from __future__ import annotations

from ..atelier import Art
from ..pixelfont import write
from ..puppet import Act, Puppet
from ..sprites import Tiles
from ..theme import CREAM, INK, MARK, TONES

__all__ = ["Signpost", "kid"]


class Signpost(Puppet):
    """Un poteau au bord de la rue : une flèche en haut, et dessous le panneau qu'on lit. Un « ? » y cache le nombre."""
    channels = dict(lit=0.0)                              # 1 : le panneau s'éclaire
    BOARD = 93                                            # le milieu du panneau, en cases au-dessus du trottoir

    def build(self):
        a = Art(27, 71)
        a.rect(11, 0, 15, 71, "iron")
        a.poly([(1, 5), (20, 5), (26, 11), (20, 17), (1, 17)], "wood", edge=True)            # sa pointe avance d'un pixel par rang
        a.round(1, 29, 25, 51, 2, "wood", edge=True)
        self.attach(Tiles([(-18, -1, 19, 3, "#6E7566"), (-12, -3, 13, -1, "#8D9484")]))      # son ombre sur le trottoir
        self.attach(a.stamp((13 / 27, 0)))                                                   # le milieu du poteau
        self.panel = self.attach(Tiles(room=1))
        number = write("?", 120)
        self.attach(number.moved(0, self.BOARD - (number.top + number.low) // 2))

    def articulate(self, pose):
        self.panel.lay([(-30, self.BOARD - 27, 30, self.BOARD + 27, MARK if pose.lit > 0.5 else CREAM)])

    def flash(self, run_time: float = 1.0) -> Act:
        """Le panneau s'éclaire deux fois."""
        return self.act(run_time, lit=lambda a: float((2 * a) % 1 < 0.5 and a < 1))


def kid() -> Tiles:
    """La tête d'un enfant, pour une bulle."""
    light, _, skin, _, dark = TONES["red"]
    head = Art(11, 10).rows(0, 0, """
...kkkkk...
..khhhssk..
.khsssssdk.
khwwwswwwdk
kswkwswkwdk
kswkwswkwdk
ksssssssddk
.kssssssdk.
..kdddddk..
...kkkkk...
""", dict(k=INK, h=light, s=skin, d=dark, w="#FFFFFF"))
    return head.stamp(contour=False)
