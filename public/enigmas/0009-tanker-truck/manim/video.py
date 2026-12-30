"""
Le camion-citerne : il brûle l'essence qu'il transporte, mais il peut laisser des bidons en route.

    python video.py                      la vidéo, ses deux bandes son et sa miniature, dans videos/
    python video.py miniature            la miniature seulement
    manimgl video.py Video               une répétition, dans une fenêtre

L'illustration, remise à plat : la route traverse le désert, de la ville A à la ville B ; le camion rouge y roule de profil, et ses
allers-retours sont fléchés sur la chaussée ; les bidons bleus attendent au bord, trois, un, puis deux. Le professeur est au volant,
et c'est lui qui raconte.

Rien n'est écrit à l'image dans une langue : des nombres, leurs unités et des lettres. Tout se mesure en cases (`FINE`).
"""
from pathlib import Path

from enigmanim import *
from enigmanim.engine import put_on_layer
from enigmanim.objets.desert import DRIVER, FRONT, SEAT, Barrel, Highway, Milestone, Span, Tanker, TownSign, Trips, town

HERE = Path(__file__).resolve().parent

GROUND = Character.GROUND
VIEW = dict(x=0, y=-19 * FINE, height=270 * FINE)                     # la miniature ; en 4K, une case fait huit points, juste
SIDE = 5                                                              # la couche de ce qui est au bord de la route, devant le camion
BARRELS = ((-87, -102), (-114, -111), (-60, -111), (6, -108), (69, -102), (99, -111))                # ceux du fond d'abord
TOWNS, SIGNS = (-186, 186), (-204, 204)                               # les villes A et B, derrière la route ; leurs panneaux, devant
PATH = -54, 50, -46                                                   # les allers-retours, en pixels : le départ, le demi-tour, l'arrivée
# La vidéo : la même image, puis avec de la place autour ; et, pour le bonjour, le professeur à sa vitre
WIDE = dict(x=0, y=26 * FINE, height=360 * FINE)
CLOSE = dict(x=57 * FINE, y=62 * FINE, height=180 * FINE)
LANES = -51, -27, 0                                                   # ses trois voies : où sont ses roues
DISTANCE = 1300                                                       # de A à B, quand on fait vraiment la route : mille kilomètres, en cases
STONES = 200, 400, 600, 800                                           # ses bornes
DEPOT = (-282, 27), (-246, 27), (-264, 78)                            # trois bidons en tas, devant les maisons de A ; à droite, devant celles de B
SKY = 187                                                             # la hauteur de ce qui est écrit au-dessus des deux dépôts
LOADING = -39, 57                                                     # où le camion s'arrête pour charger et décharger : les dépôts sont derrière lui


def at(x, y) -> dict:
    """Un endroit, en cases : y est compté depuis le bas des roues du camion."""
    return dict(x=x * FINE, y=GROUND + y * FINE)


def cruise(a: float, ramp: float = 0.14) -> float:
    """Le camion démarre, roule à vitesse constante, et s'arrête : la part du chemin déjà faite."""
    if a < ramp:
        return a * a / (2 * ramp) / (1 - ramp)
    return 1 - cruise(1 - a, ramp) if a > 1 - ramp else (a - ramp / 2) / (1 - ramp)


class Desert(Stage):
    """Le désert, les deux villes, le camion et son conducteur, les bidons."""

    def gather(self, **level):
        self.level = Level("camion", **level)
        self.road = Highway(**at(0, 0))
        self.towns = [Sprite(town((0, 6), (13, 6), (7, 0)), **at(x, 27)) for x in TOWNS]
        self.trips = Trips(*PATH, **at(0, 0))
        self.truck = Tanker(**at(0, 0))
        self.prof = put_on_layer(Teacher(**at(*SEAT), turn=20, look_x=1, right_arm=75, smile=1), DRIVER)
        self.signs = [TownSign(name, **at(x, -108)) for name, x in zip("AB", SIGNS)]
        self.barrels = [Barrel(**at(*place)) for place in BARRELS]
        self.add(self.level, self.road, *self.towns, self.trips, self.truck, self.prof,
                 *(put_on_layer(one, SIDE) for one in (*self.barrels, *self.signs)))


class Image(Desert):
    """La miniature."""

    def construct(self):
        self.gather()
        self.cut(**VIEW)
        self.freeze()
        self.wait(0.5)


class Video(Desert):
    voice = Voice(HERE / "voix" / "fr")
    music = HERE / "musique.mp3"

    def construct(self):
        self.gather(wind=0.4, calm=22, objets=[("soleil", -196, 116)], nuages=[("nuage2", -152, 129), ("nuage3", 194, 129)])     # un peu plus haut
        self.prof.hat, self.prof.leaning = 24, True                   # ses bulles partent du toit de la cabine ; ses mains sont sur le volant
        self.prof.put("nod", -FINE)                                   # quand il inspire, sa tête ne touche pas le toit
        self.stones = [put_on_layer(Milestone(km, **at(0, -105)), SIDE) for km in STONES]
        self.stock = [Barrel(shown=0, **at(*place)) for place in DEPOT]                           # trois mille litres ; et mille
        self.wanted = Barrel(shown=0, **at(-DEPOT[2][0], 27))
        self.unknown = [[Barrel(True, shown=0, **at(way * x, y)) for x, y in DEPOT] for way in (1, -1)]
        self.roadside = [(self.towns[0], TOWNS[0], 0), (self.signs[0], SIGNS[0], 0), (self.towns[1], TOWNS[1], 1), (self.signs[1], SIGNS[1], 1)]
        self.add(*self.stones)
        self.burning, self.leg, self.waving = False, 0, False
        self.wheel = Mobject()                                        # à chaque image, avant tout le reste
        self.wheel.add_updater(lambda _: self.roll())
        self.trips.put("a", 0).put("b", 0).put("c", 0)
        for one in self.barrels:
            one.put("shown", 0)
        self.bring_to_back(self.wheel)
        self.welcome()
        self.a_truck()
        self.it_burns_its_load()
        self.cans_on_the_road()
        self.questions()
        self.farewell(self.prof, at=self.prof.face())

    # ------------------------------------------------ ce qui se passe tout seul

    def roll(self):
        """Ce qui est au bord de la route glisse avec elle ; les roues tournent ; le professeur suit son volant."""
        road, truck, prof = self.road, self.truck, self.prof
        gone, away = round(road.value("gone")), road.value("away")
        for thing, home, share in self.roadside:
            thing.put("x", (home + round(share * away * DISTANCE) - gone) * FINE)
        for stone, km in zip(self.stones, STONES):                    # à la borne 200, le camion a fait deux cents kilomètres
            stone.put("x", (round(km / 1000 * DISTANCE) - gone + round(1000 * (1 - away))) * FINE)
        truck.put("rolled", round(truck.value("x") / FINE) + gone)
        if self.burning:                                              # un litre par kilomètre
            left = float(np.clip(1 - gone / DISTANCE, 0, 1))
            truck.put("litres", 1000 * left).put("fuel", left)
        if self.leg:                                                  # la flèche de son trajet s'allonge derrière lui
            x = truck.value("x") / FINE
            share = ((x + 24) / 312, (12 - x) / 312, (x + 24) / 24)[self.leg - 1]
            self.trips.put("abc"[self.leg - 1], max(share, 0.001))
        side = 0 if round(truck.value("view")) else 1 if truck.value("face") > 0 else -1
        seat = side * (SEAT[0] + 3) - round(0.15 * prof.value("turn"))                            # sa tête reste à sa place quand il la tourne
        prof.follow(truck, "body", (seat * FINE, SEAT[1] * FINE), lag=0)
        waving = prof.value("right_arm") > 45 and side < 0            # il salue le bras dehors, devant la portière
        if waving != self.waving:
            self.waving = waving
            put_on_layer(prof.parts["right"], FRONT + 1 if waving else DRIVER)

    # ------------------------------------------------ ce qu'ils savent faire ici

    def steer(self, face: int, run_time: float = 0.3) -> Act:
        """Il regarde la route, une main sur le volant."""
        return self.prof.act(run_time, turn=20 * face, look_x=face, look_y=0, right_arm=75 * (face > 0), left_arm=75 * (face < 0))

    def facing_us(self, run_time: float = 0.3) -> Act:
        return self.prof.act(run_time, turn=0, look_x=0, look_y=0)

    # ------------------------------------------------ 1. Bonjour, au volant

    def welcome(self):
        """L'iris s'ouvre sur lui, qui roule dans le désert. Il ralentit, et s'arrête entre les deux villes."""
        self.truck.put("litres", -1)
        self.road.put("gone", -760)
        self.cut(**CLOSE)
        self.roll()
        self.add(self.meanwhile(self.road.act(3.4, gone=lambda a: -760 * (1 - a) ** 2)))
        self.play(self.open_iris(center=self.prof.face(), run_time=0.9))
        self.speak("bonjour", by=self.prof, pause=0.0)
        self.play(self.facing_us())
        self.cue("enigme")
        self.play(self.prof.nod_yes(1, 0.5), self.shot(**VIEW, run_time=1.4))

    # ------------------------------------------------ 2. Mille litres, de A à B

    def a_truck(self):
        prof, truck = self.prof, self.truck
        self.speak("camion", by=prof)
        self.cue("mille")
        self.play(truck.act(0.9, litres=[(1, 1000, linear)], fuel=[(1, 1, linear)]))
        self.cue("a")
        self.play(self.signs[0].bounce(), prof.look(LEFT))
        self.cue("b")
        self.play(self.signs[1].bounce(), prof.look(RIGHT))
        self.cue("distance")
        self.span = Span(-204, 204, open=0, **at(0, 171))
        self.far = Sign(r"1000\,\mathrm{km}", zoom=2, **at(0, 206))
        self.add(self.span, self.far)
        self.play(self.shot(**WIDE, run_time=0.9), Later(self.span.act(0.6, open=1), 0.25), Later(self.far.pop(), 0.6), prof.look())
        self.cue("end")

    # ------------------------------------------------ 3. Il brûle ce qu'il transporte

    def it_burns_its_load(self):
        prof, truck, road = self.prof, self.truck, self.road
        self.speak("consomme", by=prof)
        self.play(self.span.act(0.3, open=0), self.far.vanish())
        self.remove(self.span, self.far)
        self.play(road.act(0.6, away=1), self.steer(1))
        self.cue("roule")
        self.burning = True
        truck.put("smoke", 1)
        drive = self.cues["end"] + 0.5 - self.time
        self.add(self.meanwhile(road.act(drive, gone=[(1, DISTANCE, cruise)])))
        self.play(self.facing_us(0.4))
        self.cue("litre")
        self.play(prof.say(write(r"1\,\mathrm{L} / \mathrm{km}", 136)))
        self.cue(self.cues["end"] + 0.5)
        truck.put("smoke", 0)
        self.play(prof.hush(), prof.feel("worried", shut=True))
        self.wait(0.3)

    # ------------------------------------------------ 4. Des bidons au bord de la route

    def cans_on_the_road(self):
        prof, truck, road, cans = self.prof, self.truck, self.road, self.barrels
        # Retour au départ : la route défile à l'envers, et la citerne se remplit
        self.play(road.act(0.9, gone=0), truck.act(0.9, x=-66 * FINE, y=GROUND + LANES[0] * FINE), self.shot(**VIEW, run_time=0.9),
                  prof.feel("neutral", 0.4))
        self.burning = False
        self.play(road.act(0.35, away=0), self.steer(1))
        truck.put("litres", -1)

        self.speak("bidons", by=prof, pause=0.0)
        self.leg = 1                                                  # il part, et sème ses bidons
        order = cans[1], cans[0], cans[2], cans[3], cans[4], cans[5]
        times = 0.35, 0.75, 1.15, self.cues["route"] + 0.3 - self.time, self.cues["autant"] - self.time, self.cues["autant"] + 0.3 - self.time
        trip = self.cues["autant"] + 0.2 - self.time
        truck.put("smoke", 1)
        self.play(truck.act(trip, x=[(1, 100 * FINE, cruise)], fuel=lambda a: 1 - 0.2 * a - 0.1 * sum(t < a * trip for t in times)),
                  *(Later(can.leave(truck), t) for can, t in zip(order, times)))
        self.leg = 0
        self.play(self.u_turn(-1, LANES[1]), self.trips.act(0.34, a=1))
        self.leg = 2                                                  # il revient, pendant qu'un bidon grossit
        swell = [Later(cans[3].act(0.2, frame=k), self.cues["gros"] + 0.45 * (k - 1) - self.time) for k in (1, 2)]
        self.play(truck.act(1.15, x=[(1, -100 * FINE, cruise)], fuel=0.08), *swell)
        self.leg = 0
        self.play(self.u_turn(1, LANES[2]), self.trips.act(0.34, b=1), cans[3].act(0.2, frame=0))
        self.play(truck.act(0.2, fuel=1))
        self.leg = 3                                                  # il repart, et les reprend tous
        trip, times = 1.9, (0.3, 0.45, 0.6, 1.0, 1.42, 1.57)
        self.play(truck.act(trip, x=[(1, 100 * FINE, cruise)]), *(Later(can.board(truck), t) for can, t in zip(order, times)))
        self.leg = 0
        truck.put("smoke", 0)

    def u_turn(self, face: int, lane: float, view: int = 2, run_time: float = 0.34) -> Animation:
        """Un demi-tour : on voit le camion un instant de dos (view=2) ou de face (1) ; il finit du côté `face`, sur cette voie."""
        across = lambda a: 0.2 < a < 0.8
        look = lambda full: lambda a: 0 if across(a) else full * (face if a > 0.5 else -face)
        hand = lambda side: lambda a: 0 if across(a) else 75 * ((face if a > 0.5 else -face) == side)
        return AnimationGroup(
            self.truck.act(run_time, view=lambda a: view if across(a) else 0, face=lambda a: face if a > 0.5 else -face, y=GROUND + lane * FINE),
            self.prof.act(run_time, turn=look(20), look_x=look(1), right_arm=hand(1), left_arm=hand(-1)))

    # ------------------------------------------------ 5. Les trois questions

    def go(self, end: int, run_time: float) -> Animation:
        """Il va d'un dépôt à l'autre, et fait demi-tour : sa citerne est du côté du dépôt."""
        return AnimationGroup(self.truck.act(run_time - 0.34, x=[(1, LOADING[end] * FINE, cruise)]),
                              Later(self.u_turn(-1 if end else 1, 0, view=1), run_time - 0.34))

    def label(self, side: int, text: str) -> Sign:
        """Ce qui est écrit au-dessus d'un dépôt : 0, celui de A ; 1, celui de B."""
        return Sign(text, zoom=2, **at((-1, 1)[side] * 226, SKY))

    def questions(self):
        prof, truck, trips = self.prof, self.truck, self.trips
        stock, wanted, (unknown, brought) = self.stock, self.wanted, self.unknown
        self.add(*stock, wanted, *unknown, *brought, truck, prof)

        # Retour à la ville A : il y a trois mille litres au dépôt. Combien peut-il en apporter en B ? Sur la citerne, on ne
        # lit plus que ce qu'elle peut contenir : ce qu'il en reste à chaque voyage, c'est toute l'énigme
        self.speak("q1", by=prof, pause=0.45, land=("depot", 1.8))
        self.play(trips.act(0.3, a=0, b=0, c=0), self.shot(**WIDE, run_time=1.0), self.u_turn(-1, 0, view=1),
                  Later(truck.act(0.02, litres=1000, fuel=0), 0.17), Later(self.go(0, 1.4), 0.34))
        self.cue("depot")
        three = self.label(0, r"3000\,\mathrm{L}")
        self.play(self.facing_us(), *(Later(can.appear(), 0.15 * k) for k, can in enumerate(stock)), Later(three.pop(), 1.5))
        self.cue("max")
        most = self.label(1, r"\max\,?")
        self.play(self.steer(1), Later(self.go(1, 1.7), 0.1), Later(most.pop(), 0.75))
        self.cue("arrive")
        self.play(self.facing_us(), *(Later(can.leave(truck), 0.15 * k) for k, can in enumerate(brought)))

        # De combien a-t-il besoin en A, pour apporter mille litres en B ?
        self.speak("q2", by=prof, pause=0.7, land=("q2", 1.65))
        self.play(most.vanish(), three.vanish(), *(can.vanish() for can in brought), self.go(0, 1.6))
        self.cue("q2")
        least = self.label(0, r"\min\,?")
        self.play(self.facing_us(), *(can.vanish(0.2) for can in stock), *(Later(can.appear(), 0.2 + 0.12 * k) for k, can in enumerate(unknown)),
                  Later(least.pop(), 0.6))
        self.cue("apporte")
        one = self.label(1, r"1000\,\mathrm{L}")
        self.play(self.steer(1), Later(self.go(1, 1.6), 0.1), Later(one.pop(), 1.45))
        self.play(self.facing_us(), wanted.leave(truck))

        # Le plus qu'il peut apporter en B, d'après ce qu'il y a en A
        self.speak("q3", by=prof, pause=0.7, land=("q3", 1.65))
        self.play(least.vanish(), one.vanish(), wanted.vanish(), self.go(0, 1.6))
        self.cue("q3")
        self.play(self.facing_us())
        self.play(self.steer(1), Later(self.go(1, 1.7), 0.1), Later(most.pop(), 0.75))
        self.play(self.facing_us(), *(Later(can.leave(truck), 0.15 * k) for k, can in enumerate(brought)))
        self.cue("fonction")
        self.play(self.label(0, "x").pop(), Later(most.vanish(), 0.5), Later(self.label(1, "f(x)").pop(), 0.75))


class VideoEN(Video):
    """La même vidéo, à l'image près : seule la voix change. Les deux récits ont exactement les mêmes instants."""
    voice = Voice(HERE / "voix" / "en", lips=HERE / "voix" / "fr")


if __name__ == "__main__":
    make_video(Video, VideoEN, Image)
