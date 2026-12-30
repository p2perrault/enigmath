"""
Les âges des enfants : leur produit fait 36, leur somme est sur un panneau, et l'aîné est un garçon.

    python video.py                      la vidéo, ses deux bandes son et sa miniature, dans videos/
    python video.py miniature            la miniature seulement
    manimgl video.py Video               une répétition, dans une fenêtre

La rue de l'illustration, qui file vers l'horizon à travers la prairie. Le professeur, qui aime les énigmes, joue monsieur A (sa
lettre est sous son nœud papillon) : il raconte la rencontre avec son vieil ami, monsieur B, et chacun dit ses répliques. Ses
trois enfants, cachés derrière lui, viennent jouer l'énoncé : un « ? » sur le torse, ils forment « ? × ? × ? = 36 », puis
« ? + ? + ? = », jusqu'au panneau. Le nombre qu'on y lit reste caché : c'est une réponse. Pour les questions, ils portent les
lettres a, b, c, et trois autres enfants, d, e, f : ce sont les deux triplets.

Rien n'est écrit à l'image dans une langue : des signes, des nombres et des lettres. Tout se mesure en cases (`FINE`).
"""
from pathlib import Path

from enigmanim import *
from enigmanim.objets.rue import Signpost, kid

HERE = Path(__file__).resolve().parent

GROUND = Character.GROUND
VIEW = dict(x=0, y=22 * FINE, height=270 * FINE)                      # sur la grille : en 4K, une case fait huit points, juste
FRIEND, PROF, POST = (-64, 0), (32, 0), (186, -41)                    # monsieur B, le professeur, le pied du panneau
CHILDREN = ((-92, 1, 0), (-16, -1, 0), (60, 0, -1))                   # devant eux : x, et leur regard, comme sur l'illustration
NEARER = -68                                                          # ... et leurs pieds, plus bas : ils sont plus près de nous
# La vidéo. Ses cadrages : le professeur, au début ; avec son ami ; puis VIEW, sauf pour ses enfants et la photo de famille
CLOSE = dict(x=-20 * FINE, y=17 * FINE, height=180 * FINE)
TWO = dict(x=-16 * FINE, y=33 * FINE, height=180 * FINE)
KIDS = dict(x=-16 * FINE, y=-21 * FINE, height=180 * FINE)
FAMILY = dict(x=-48 * FINE, y=57 * FINE, height=216 * FINE)
START, MIDDLE = -20, 0                                                # où est le professeur au début ; entre les deux triplets
TRIPLES = (-194, -124, -54), (54, 124, 194)
PORTRAIT = (-140, -71, 95), 8                                         # à la fin, ses enfants à côté de lui ; son bras levé ne touche personne
FAR = 300                                                             # hors de l'image, à gauche ou à droite


def at(x, y) -> dict:
    """Un endroit de la rue, en cases."""
    return dict(x=x * FINE, y=GROUND + y * FINE)


def spot(x, y) -> tuple[float, float]:
    """Le même, en deux nombres."""
    return x * FINE, GROUND + y * FINE


class Street(Stage):
    """La rue, monsieur B, le professeur, ses trois enfants et le panneau."""

    def gather(self, **level):
        self.level = Level("ages", **level)                           # en premier : il donne leur couleur aux ombres
        self.friend = Character("B", "blue", **at(*FRIEND), turn=8, look_x=1)
        self.prof = Teacher("A", **at(*PROF), turn=-10, look_x=-1)
        self.children = [Child(**at(x, NEARER), look_x=look_x, look_y=look_y, smile=1) for x, look_x, look_y in CHILDREN]
        self.post = Signpost(**at(*POST))
        self.add(self.level, self.post, self.friend, self.prof, *self.children)


class Image(Street):
    """La miniature, comme l'illustration : « 36 », dit le professeur, et il montre le panneau. Monsieur B cherche encore."""

    def construct(self):
        self.gather()
        self.play(self.friend.say("?"), self.prof.say("!"))
        self.play(self.friend.say("?", keep=True), self.prof.say("36", keep=True), self.prof.raise_arm("right", 90))
        self.cut(**VIEW)
        self.freeze()
        self.wait(0.5)


class Video(Street):
    voice = Voice(HERE / "voix" / "fr")
    music = HERE / "musique.mp3"

    def construct(self):
        self.gather(wind=0.4, calm=40)
        self.prof.put("x", START * FINE).put("turn", 0).put("look_x", 0)
        self.friend.put("x", -FAR * FINE)
        self.cousins = [Child("orange", letter, **at(FAR, NEARER), smile=1, badge=0) for letter in "def"]
        for child in self.children:                                   # loin sous l'image, en attendant
            child.put("y", GROUND - FAR * FINE).put("look_x", 0).put("look_y", 0).put("badge", 0)
        self.everyone = [self.post, self.friend, self.prof, *self.children, *self.cousins]
        self.add(*self.cousins)
        self.depth = Mobject()
        self.depth.add_updater(lambda _: self.depth_order())
        self.add(self.depth)
        self.welcome()
        self.old_friend()
        self.any_children()
        self.their_product()
        self.their_sum()
        self.the_eldest()
        self.how_old()
        self.another_product()
        self.two_triples()
        self.nothing_in_common()
        self.no_prime_power()
        self.four_primes()
        self.a_family()
        self.farewell(self.prof, *(self.smile(child) for child in self.children), at=self.prof.face(), crowd=self.children)

    # ------------------------------------------------ ce qu'ils savent faire ici

    def depth_order(self):
        """Celui qui est plus près de nous passe devant."""
        for rank, one in enumerate(sorted(self.everyone, key=lambda one: -one.value("y"))):
            if one.z_index != 1 + rank:
                put_on_layer(one, 1 + rank)

    def smile(self, who, run_time=0.3) -> Act:
        """Il sourit, les yeux ouverts."""
        return who.act(run_time, **{**MOODS["neutral"], "smile": 1})

    def label(self, child: Child, text: str, delay: float = 0.0) -> Animation:
        """Une lettre, ou un « ? », apparaît sur son torse, et il sautille."""
        child.letter = text
        return Later(AnimationGroup(child.act(0.1, badge=1), child.jump(0.22, 0.45)), delay)

    def signs(self, *signs) -> list[Sign]:
        """De grands signes entre les enfants, à la hauteur de leurs bras : (un signe, x)."""
        self.written = [Sign(text, zoom=2, **at(x, NEARER + 24)) for text, x in signs]
        self.add(*self.written)
        return self.written

    def rub_out(self, run_time=0.2) -> list[Animation]:
        """Ces signes disparaissent."""
        gone, self.written = [sign.vanish(run_time) for sign in self.written], []
        for animation in gone:
            animation.remover = True
        return gone

    def quiet(self) -> list[Animation]:
        """Toutes les bulles se ferment."""
        return [who.hush() for who in (self.prof, self.friend) if who.speech]

    # ------------------------------------------------ 1. Bonjour, dans la rue

    def welcome(self):
        prof = self.prof
        self.cut(**CLOSE)
        self.play(self.open_iris(center=prof.face()))
        self.speak("bonjour", by=prof, land=("enigme", 1.2))
        self.play(prof.wave(run_time=1.1))
        self.cue("enigme")
        self.play(prof.gesture(angle=75))

    # ------------------------------------------------ 2. Un vieil ami

    def old_friend(self):
        """Monsieur B arrive par la gauche ; ils se tapent dans la main."""
        prof, friend = self.prof, self.friend
        self.speak("rencontre", by=prof, pause=0.4)
        self.meanwhile(Later(friend.walk_to(FRIEND[0] * FINE, run_time=2.2), 0.7))
        self.play(self.shot(**TWO, run_time=1.6), prof.walk_to(PROF[0] * FINE, run_time=1.2))
        self.cue(self.cues["ami"] + 0.6)
        self.play(prof.look(LEFT), prof.feel("surprised", shut=True))
        self.cue("salut")
        clap = [(0.35, 165, ease_out), (0.5, 142), (0.62, 160), (0.72, 160), (1, 0)]
        self.play(prof.feel("happy", shut=True), friend.feel("happy", shut=True), prof.act(1.1, left_arm=clap), friend.act(1.1, right_arm=clap))
        self.play(prof.look(), self.smile(prof), self.smile(friend))

    # ------------------------------------------------ 3. « Tu as des enfants ? »

    def any_children(self):
        """Ils étaient cachés derrière lui : ils sortent l'un après l'autre et courent devant."""
        prof, friend = self.prof, self.friend
        self.speak("enfants", by={"": friend, "a1": prof, "b2": friend}, pause=0.3)
        self.play(friend.say(row(kid(), write("?"), gap=9)), prof.look(LEFT))
        self.cue("a1")
        for k, child in enumerate(self.children):
            self.meanwhile(Later(self.come_out(child, CHILDREN[k][0]), 0.1 + 0.28 * k))
        self.meanwhile(self.shot(**VIEW, run_time=1.3))
        self.play(friend.hush(), prof.say("3"), prof.feel("happy", shut=True), prof.act(0.35, left_arm=[(1, 60, overshoot)], right_arm=[(1, 60, overshoot)]))
        self.play(friend.look(RIGHT + DOWN), friend.feel("surprised", shut=True))
        self.cue("b2")
        self.play(prof.hush(), prof.act(0.3, left_arm=0, right_arm=0), prof.feel("neutral"), friend.say("?"), friend.look(RIGHT), friend.feel("neutral"))
        self.play(*(self.label(child, "?", 0.2 * k) for k, child in enumerate(self.children)))

    def come_out(self, child, x) -> Act:
        """Un enfant sort de derrière le professeur, par la droite, et court à sa place."""
        way = PROF[0] + 70
        far = abs(way - x)
        return child.walk_along(spot(way, 2), spot(x, NEARER), start=spot(PROF[0], 4), run_time=0.75 + far / 220, facing=(0, 0))

    # ------------------------------------------------ 4. Le produit

    def their_product(self):
        """Les enfants jouent l'égalité : ? × ? × ? = 36."""
        prof, friend = self.prof, self.friend
        self.speak("produit", by={"": prof, "b3": friend}, pause=0.45)
        self.play(prof.look(), prof.say("!"), prof.raise_arm("right", 150), self.smile(prof))
        self.cue("produit")
        first, second, equal, total = self.signs((r"\times", -54), (r"\times", 22), ("=", 96), ("36", 142))
        self.play(prof.look(LEFT), prof.act(0.35, right_arm=0), prof.feel("neutral"), first.pop(), Later(second.pop(), 0.3))
        self.cue(self.cues["b3"] - 1.25)
        self.play(prof.say("36", keep=True), equal.pop(), total.pop())
        self.cue("b3")
        self.play(friend.say("?", keep=True), friend.gesture(run_time=1.2, angle=55))
        self.wait(0.4)
        self.play(*self.rub_out(), *(child.act(0.1, badge=0) for child in self.children))

    # ------------------------------------------------ 5. La somme

    def their_sum(self):
        """L'image de la miniature ; puis ? + ? + ? =, et le panneau."""
        prof, friend = self.prof, self.friend
        self.speak("panneau", by={"": prof, "b4": friend}, pause=0.45)
        self.play(prof.raise_arm("right", 90), prof.look(RIGHT), friend.look(RIGHT), *(child.look(RIGHT) for child in self.children))
        self.play(self.post.flash())
        self.play(prof.look(LEFT), friend.look(RIGHT))
        self.cue("somme")
        first, second, equal = self.signs(("+", -54), ("+", 22), ("=", 118))
        self.play(*(self.label(child, "?") for child in self.children), first.pop(), second.pop())
        self.cue(self.cues["pense"] - 1.5)
        self.play(equal.pop(), self.post.flash())
        self.cue("pense")
        self.play(*self.quiet(), prof.act(0.35, right_arm=0), prof.look(), friend.ponder(), friend.look(RIGHT + 0.5 * UP))
        self.cue("b4")
        self.play(friend.rest(), friend.say("?"), friend.look(RIGHT), prof.look(LEFT))
        self.play(friend.shake_head(run_time=1.0), *self.rub_out(), *(child.act(0.1, badge=0) for child in self.children))

    # ------------------------------------------------ 6. L'aîné

    def the_eldest(self):
        """L'aîné est un garçon ; et monsieur B a trouvé."""
        prof, friend, (one, two, three) = self.prof, self.friend, self.children
        self.speak("aine", by={"": prof, "dit": friend}, pause=0.45)
        self.play(friend.hush(), prof.raise_arm("right", 150), prof.look(LEFT))
        self.cue("aine")
        self.play(prof.say(write("♂", 120)), two.eureka(shut=True), one.look(RIGHT), three.look(LEFT))
        self.play(self.smile(two))
        self.cue("trouve")
        self.play(prof.act(0.35, right_arm=0), friend.act(0.5, look_x=0, look_y=1, turn=0), friend.feel("surprised", shut=True))
        self.cue("dit")
        self.play(friend.eureka(shut=True), friend.say("!", gesture=False))

    # ------------------------------------------------ 7. Quels âges ont-ils ?

    def how_old(self):
        """Monsieur B s'en va, sans rien nous dire ; et l'on s'approche des enfants."""
        prof, friend = self.prof, self.friend
        self.speak("q1", by=prof, pause=0.7)
        self.play(*self.quiet(), self.smile(friend), prof.look(), *(child.look() for child in self.children))
        self.meanwhile(friend.walk_to(-FAR * FINE, run_time=2.4))
        self.meanwhile(self.shot(**KIDS, run_time=1.2))
        self.cue("q1")
        self.play(prof.gesture(run_time=1.2, angle=60), *(self.label(child, "?", 0.22 * k) for k, child in enumerate(self.children)))

    # ------------------------------------------------ 8. Un autre produit

    def another_product(self):
        prof = self.prof
        self.speak("q2", by=prof, pause=0.8)
        self.play(self.shot(**VIEW, run_time=1.1))
        self.cue("autre")
        self.play(prof.say(write("N = \\;?", 120)), prof.raise_arm("right", 150))
        self.cue("n36")
        self.play(prof.speech[-1].turn_into(write(r"N \neq 36", 120)), prof.act(0.35, right_arm=0))
        self.cue("meme")
        self.play(prof.raise_arm("right", 90), self.post.flash(run_time=1.2), *(child.look(RIGHT) for child in self.children))
        self.cue("liste")
        self.play(prof.speech[-1].turn_into(stack(write(r"N \neq 36"), write(r"N \le 100"))), prof.act(0.35, right_arm=0), *(child.look() for child in self.children))

    # ------------------------------------------------ 9. Deux triplets

    def two_triples(self):
        """Les enfants du professeur et trois autres enfants, de part et d'autre : a, b, c et d, e, f."""
        prof = self.prof
        self.speak("ntc", by=prof, pause=0.7)
        self.play(prof.say(row(write("N", 120), write("★★★").set_fill(COLORS["orange"]), gap=10)))
        self.cue(self.cues["triplets"] - 0.65)
        for child in self.children:
            child.put("badge", 0)
        self.play(prof.hush(), prof.walk_to(MIDDLE * FINE, run_time=0.9, turn_head=False),
                  *(child.walk_to(x * FINE, run_time=1.1) for child, x in zip(self.children, TRIPLES[0])),
                  *(Later(child.walk_to(x * FINE, run_time=1.2), 0.1 * k) for k, (child, x) in enumerate(zip(self.cousins, TRIPLES[1]))))
        self.cue("a")
        self.play(prof.look(LEFT + 0.4 * DOWN), *(self.at(text, self.label(child, text)) for child, text in zip(self.children, "abc")))
        self.cue("d")
        self.play(prof.look(RIGHT + 0.4 * DOWN), *(self.at(text, self.label(child, text)) for child, text in zip(self.cousins, "def")))
        self.cue("vaut")
        self.play(prof.look(), prof.say("abc = N = def"), *(sign.pop() for sign in self.signs(*((r"\times", x) for x in (-159, -89, 89, 159)))))
        self.cue("nom")
        self.play(*(child.feel("suspicious", shut=True) for child in (*self.children, *self.cousins)))

    # ------------------------------------------------ 10. Rien en commun

    def nothing_in_common(self):
        prof, red, orange = self.prof, self.children, self.cousins
        self.speak("q3", by=prof, pause=0.7)
        self.play(prof.hush(), *self.rub_out(), *(child.act(0.25, **{**MOODS["neutral"], "smile": 1}) for child in (*red, *orange)))
        self.cue("q3")
        self.play(prof.say(r"\{a, b, c\} \cap \{d, e, f\} = \varnothing", slide=-14))
        self.play(*(child.look(RIGHT) for child in red), *(child.look(LEFT) for child in orange))
        self.cue("commun")
        self.play(*(child.shake_head(run_time=1.1) for child in (*red, *orange)))

    # ------------------------------------------------ 11. à 13. Les nombres premiers

    def no_prime_power(self):
        """Les trois autres s'en vont ; ceux du professeur viennent à côté de lui, et l'on s'approche."""
        prof = self.prof
        self.speak("q4", by=prof, pause=0.8)
        places, middle = PORTRAIT
        for k, child in enumerate(self.cousins):
            self.meanwhile(Later(child.walk_to(FAR * FINE, run_time=1.4), 0.1 * (2 - k)))
        self.play(prof.hush(), prof.walk_to(middle * FINE, run_time=0.7, turn_head=False), self.shot(**FAMILY, run_time=1.4),
                  *(child.walk_along(spot(x, 0), run_time=seconds, facing=(0, 0)) for child, x, seconds in zip(self.children, places, (0.8, 0.8, 1.3))))
        self.cue("q4")
        self.play(prof.say(write("N", 120)))
        self.cue("puissance")
        self.play(prof.speech[-1].turn_into(write(r"N \neq p^k", 120)), *(who.shake_head(run_time=1.0) for who in (prof, *self.children)))

    def four_primes(self):
        prof, (one, two, _) = self.prof, self.children
        self.speak("q5", by=prof, pause=0.7)
        self.play(prof.hush())
        self.cue("quatre")
        self.play(prof.say(r"N = p_1\, p_2\, p_3\, p_4 \cdots"), prof.raise_arm("right", 150), *(child.look(way) for child, way in zip(self.children, (RIGHT, RIGHT, LEFT))))
        self.cue("distincts")
        self.play(prof.speech[-1].turn_into(stack(write(r"N = p_1\, p_2\, p_3\, p_4 \cdots"), write(r"p_1 \le p_2 \le p_3 \le p_4"))), prof.act(0.35, right_arm=0))
        self.play(one.look(RIGHT), two.look(LEFT))                    # deux pareils : ils se regardent
        self.play(one.nod_yes(1, 0.5), two.nod_yes(1, 0.5))

    def a_family(self):
        prof = self.prof
        self.speak("q6", by=prof, pause=0.7)
        self.play(prof.hush(), *(child.look() for child in self.children))
        self.cue("q6")
        self.play(prof.say(r"p \in \mathbb{P}"))
        self.cue("deux")
        self.play(prof.speech[-1].turn_into(write(r"p, \; 2p - 1 \in \mathbb{P}")))
        self.cue("n")
        self.play(prof.speech[-1].turn_into(stack(write(r"p, \; 2p - 1 \in \mathbb{P}"), write(r"N = p^2\, (2p - 1)^2"))), prof.raise_arm("right", 150))
        self.cue("curieux")
        self.play(prof.act(0.35, right_arm=0), *(Later(child.jump(0.35, 0.6), 0.12 * k) for k, child in enumerate(self.children)))


class VideoEN(Video):
    """La même image, avec la voix anglaise ; les bouches suivent la voix française, à laquelle l'anglaise est accordée."""
    voice = Voice(HERE / "voix" / "en", lips=HERE / "voix" / "fr")


if __name__ == "__main__":
    make_video(Video, VideoEN, Image)
