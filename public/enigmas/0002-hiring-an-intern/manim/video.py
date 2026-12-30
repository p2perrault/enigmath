"""
Le stagiaire : une entreprise fait passer des entretiens et ne regarde que la note.

    python video.py                      la vidéo, ses deux bandes son et sa miniature, dans videos/
    python video.py miniature            la miniature seulement
    manimgl video.py Video               une répétition, dans une fenêtre

Tout se passe dans le bureau du professeur, qui fait passer les entretiens, comme sur la miniature. Le relevé de notes d'un
étudiant est le carré qu'il tient à la main.

Le récit est dans voix/, une phrase par fichier, et l'image se cale toute seule sur la voix : aucun instant n'est écrit
ici. Rien n'est écrit à l'image dans une langue : des notes, des symboles et des formules. Tout se mesure en cases (`FINE`).
"""
from pathlib import Path

from enigmanim import *
from enigmanim.actions import MOODS
from enigmanim.objets.bureau import Cursor, Focus, Spread, etoile, releve
from enigmanim.objets.meubles import on_floor, plante, poste
from enigmanim.theme import GRASS_SHADE

HERE = Path(__file__).resolve().parent

GROUND = Character.GROUND

# La file, comme sur l'illustration : six étudiants tous pareils, en bleu, chacun avec sa note, les mêmes et
# dans le même ordre : le premier devant le bureau, le dernier dans la porte. Plus un étudiant est loin, plus ses pieds
# sont haut sur le parquet. À ce pas-là (45 et 18 cases), les yeux et les notes se voient en entier, et aucune miette de
# décor ne reste entre les contours.
SCORES = (0.5, 0.4, 0.6, 0.8, 0.9, 0.3)
STEP, RISE = 45, 18
SHEET_ARM = 45                    # le bras qui tient la feuille, écarté du corps comme sur l'illustration

# Le protocole de la deuxième question : l'étudiant du passage i a sa note entre a_i, qui décroît, et b_i, qui croît.
# Les six de l'illustration, dans leur ordre, le respectent.
LOW = (0.44, 0.37, 0.29, 0.20, 0.10, 0.02)
HIGH = (0.58, 0.66, 0.74, 0.83, 0.91, 0.99)
CLASS = (0.6, 1.5, 3, 5, 6.5, 6, 4.5, 3, 1.8, 0.8)      # la répartition des notes dans l'université, de 0 à 1

BOSS, BACK, DESK = 64, 18, 64     # le professeur, debout derrière son bureau
SILL, DOOR = 93, (-255, 99)       # au-dessus de SILL, on est dehors ; DOOR : dans l'embrasure
AWAY = 80                         # dehors, derrière le mur, à droite de la fenêtre : on ne le voit plus

WHOLE = dict(x=-108.5 * FINE, y=77 * FINE, height=266 * FINE)        # le cadrage de la miniature : tout le bureau
DUO = dict(x=-44 * FINE, y=50 * FINE, height=200 * FINE)             # l'entretien
EDGE = 119                        # le bord droit de l'image, à une marge près
VERDICT = (64 * FINE, 54 * FINE)  # la bulle où il pense « oui » ou « non »

CHANCE = r"\mathbb{P}(\checkmark = \bigstar) \ge 1/e"
HALF = r"\mathbb{E}[\checkmark] \ge \tfrac{1}{2}\, \mathbb{E}[\bigstar]"      # le recruté vaut la moitié du meilleur
BETTER = r"\mathbb{E}[\checkmark] \ge \;?\; \mathbb{E}[\bigstar]"


def cell(x: float, y: float) -> np.ndarray:
    """Un point du parquet : x depuis le milieu de la scène, y au-dessus des pieds du premier de la file, en cases."""
    return np.array([x * FINE, GROUND + y * FINE])


def place(k: int) -> np.ndarray:
    """La k-ième place de la file ; 0 : devant le bureau."""
    return cell(-42 - STEP * k, RISE * k)


class Student(Character):
    """
    Un étudiant de l'université, en bleu, sans lettre. Son relevé de notes est le carré qu'il tient à la main : sa note
    d'un côté, de l'autre la fourchette [a_i, b_i] où elle est tirée.
    """
    channels = dict(
        Character.channels,
        sheet=1.0,            # sa feuille : 1 tenue, 0 rangée
        note=5.0,             # sa note, en dixièmes
        side=0.0,             # 0 : la note ; 1 : la fourchette ; entre les deux, il la retourne
        lo=0.0, hi=1.0,       # la fourchette
        mark=-1.0,            # la note que l'on tire dedans, un trait rouge (-1 : aucun)
        lit=0.0,              # 1 : la feuille surlignée
        puff=0.0,             # la feuille gonflée de quelques cases
        star=0.0,             # l'étoile du meilleur, au-dessus de la tête
    )

    def __init__(self, score: float, **pose):
        super().__init__("", "blue", **{"note": 10 * score, **pose})
        self.score = score
        self.page = self.attach(Tiles(room=44), to=self.joint("sheet", parent="body"))
        self.prize = self.attach(etoile().stamp((0.5, 0)).moved(0, 102), to=self.joint("star", at=(0, 102 * FINE), parent="head"))
        self.nape = self.attach(Tiles(room=1), to="body", below=self.parts["left"])       # voir `line_up`
        self.line_up(False)

    def line_up(self, queueing: bool = True):
        """Dans la file, les contours se touchent : pas d'ombre qui dépasse sous la feuille du suivant, ni de miettes de décor au cou."""
        self.queueing = queueing
        self.shadow = (24, 21) if queueing else (34, 27)
        self.nape.lay([(16, 52, 24, 59, "#060608")] if queueing else [])
        return self

    def articulate(self, pose):
        super().articulate(pose)
        if "star" not in self.joints:                # la feuille et l'étoile ne sont pas encore là
            return
        # La feuille est au bout du bras gauche, quel que soit son angle
        a, held = np.radians(15 * round(pose.left_arm / 15)), float(pose.sheet > 0.5)
        self.bend("sheet", 0, ((-26 - 28 * np.sin(a)) * FINE, (46 - 28 * np.cos(a)) * FINE), (held, held))
        behind = 0.5 < pose.side % 2 < 1.5
        self.page.lay(releve(
            None if behind else pose.note / 10, pose.lo, pose.hi, pose.mark if pose.mark >= 0 else None,
            turn=1 - abs(np.cos(PI * pose.side)), lit=pose.lit > 0.5, puff=round(pose.puff),
        ))
        size = round(3 * max(pose.star, 0)) / 3
        self.bend("star", 0, (0, 0), (size, size))

    # ------------------------------------------------- ce qu'il fait de sa feuille

    def take_out(self, run_time=0.5) -> Act:
        """Il sort sa feuille et la montre."""
        return self.act(run_time, left_arm=[(0.6, SHEET_ARM, ease_out)], sheet=[(0.4, 0), (0.41, 1)],
                        puff=[(0.41, 0), (0.7, 2), (1, 0)])

    def put_away(self, run_time=0.4) -> Act:
        return self.act(run_time, sheet=[(0.3, 1), (0.31, 0)], left_arm=[(0.3, SHEET_ARM), (1, 0)])

    def turn_over(self, side: int, run_time=0.36) -> Act:
        """Il retourne sa feuille : 0, sa note ; 1, la fourchette."""
        return self.act(run_time, side=side, mark=-1)

    def show(self, lit: int = 1, run_time=0.35) -> Act:
        """Sa feuille s'allume (ou s'éteint)."""
        return self.act(run_time, lit=lit, puff=[(0.5, 2), (1, 0)] if lit else 0)

    def draw_lots(self, score: float, run_time=1.6, low=0.0, high=1.0) -> Act:
        """Tirage au sort : les notes défilent sur sa feuille, de moins en moins vite, et s'arrêtent sur `score`."""
        pool = [tenth for tenth in range(11) if low <= tenth / 10 <= high]
        n, rng = max(round(8 * run_time), 3), np.random.default_rng(round(1000 * score + 100 * low))
        seen = [round(10 * score)]                   # à l'envers : la dernière, puis celles d'avant, jamais deux fois de suite
        while len(seen) < n and len(pool) > 1:
            seen.append(int(rng.choice([tenth for tenth in pool if tenth != seen[-1]])))
        seen.reverse()
        since = (np.arange(len(seen)) / len(seen)) ** 1.6
        self.score = score
        return self.act(run_time, note=lambda a: seen[int(np.searchsorted(since, a, side="right")) - 1])

    def wander(self, score: float, run_time=2.0) -> Act:
        """Un trait se promène au hasard dans la fourchette, puis s'arrête sur `score`."""
        low, high = self.value("lo"), self.value("hi")
        n, rng = max(round(6 * run_time), 3), np.random.default_rng(7)
        spots = [*(low + (high - low) * rng.permutation(np.linspace(0.05, 0.95, n - 1))), score]
        since = (np.arange(n) / n) ** 1.4
        return self.act(run_time, mark=lambda a: spots[int(np.searchsorted(since, a, side="right")) - 1])

    def shine(self, star: int = 1, run_time=0.4) -> Act:
        """L'étoile du meilleur apparaît au-dessus de sa tête (ou disparaît)."""
        return self.act(run_time, star=[(1, star, overshoot if star else ease_out)])


class Interviews(Stage):
    """
    Le décor et la troupe : le bureau du professeur, qui fait passer les entretiens, et la file des étudiants, qui
    entre par la porte du fond. Par la porte et la fenêtre, on voit passer ceux qui sont dehors.
    """

    def gather(self, inside: bool = True):
        """Tout le monde. `inside=False` : les étudiants sont encore dehors, leur feuille rangée."""
        level = Level("stagiaire", wind=0.5)
        self.boss = Teacher(x=BOSS * FINE, y=GROUND + BACK * FINE, turn=-15, look_x=-0.8)
        self.desk = Prop(on_floor(poste()), x=DESK * FINE, y=GROUND)
        self.plant = Prop(on_floor(plante(), foot=20), x=-296 * FINE, y=GROUND - 12 * FINE)
        self.line = []                                             # la file, du premier au dernier
        for k, score in enumerate(SCORES):
            x, y = place(k) if inside else cell(70 + STEP * k, DOOR[1])
            held = dict(turn=6, look_x=1, left_arm=SHEET_ARM) if inside else dict(sheet=0, look_x=-1, turn=-10)
            self.line.append(Student(score, x=x, y=y, lo=LOW[k], hi=HIGH[k], **held))
        self.others = [] if inside else [Student(0.7, x=AWAY * FINE, y=GROUND + DOOR[1] * FINE, sheet=0) for _ in range(2)]
        self.cursor, self.focus = Cursor("i"), Focus()
        self.add(level, *self.line, *self.others, self.boss, self.desk, self.plant, self.cursor, self.focus)
        self.students = list(self.line)
        # À chaque image, chacun prend la couche de sa profondeur : les plus proches devant ; ceux qui sont dehors,
        # derrière le mur
        self.depth = Group()
        self.depth.add_updater(lambda _: self.depth_order())
        self.add(self.depth)

    def depth_order(self):
        people = sorted([*self.students, *self.others, self.boss, self.desk, self.plant], key=lambda one: (-one.value("y"), -one.value("x")))
        for rank, one in enumerate(people):
            out = one.value("y") > GROUND + SILL * FINE                 # dehors : devant la prairie, derrière le mur
            layer = OUTSIDE + 1 + rank if out else 1 + rank
            if one.z_index != layer:
                put_on_layer(one, layer)
                one.ground = GRASS_SHADE if out else None                # l'ombre sur l'herbe, ou sur le parquet
        spots = np.array([(s.value("x"), s.value("y")) for s in self.students])
        for s, spot in zip(self.students, spots):          # celui qui a quelqu'un juste devant lui
            queueing = bool((np.abs(spots - spot - (STEP * FINE, -RISE * FINE)).max(1) < 0.6 * FINE).any())
            if queueing != s.queueing:
                s.line_up(queueing)

    def frame_to(self, view: dict, run_time: float = 1.0) -> Animation:
        return self.shot(view["x"], height=view["height"], y=view["y"], run_time=run_time)

    def muse(self, content) -> Animation:
        """Une grande pensée du professeur, au-dessus de lui : elle s'étend vers la gauche juste assez pour tenir dans l'image."""
        content = write(content)
        half = (content.wide + 20) / 2
        lean = min(EDGE - BOSS - half, 0) / max(half - 24, 1)
        return self.boss.think(content, side=UP + max(lean, -1) * RIGHT, lift=9 * FINE)       # plus haut que la cimaise

    # ------------------------------------------------------ allées et venues

    def arrive(self, speed=5.2) -> Animation:
        """Les six arrivent de l'université l'un derrière l'autre : leurs têtes passent à la fenêtre, puis ils entrent et se rangent."""
        return AnimationGroup(*(
            s.walk_along(cell(*DOOR), cell(DOOR[0], RISE * 5), place(k), speed=speed, facing=RIGHT) for k, s in enumerate(self.line)
        ))

    def leave(self, student: Student, speed=4.8) -> Act:
        """Refusé, il passe devant les autres, sort par la porte et s'en va : on le revoit à la fenêtre."""
        self.line.remove(student)
        return student.walk_along(cell(-62, -12), cell(-284, 8), cell(-290, 62), cell(DOOR[0], RISE * 5), cell(*DOOR),
                                  cell(AWAY, DOOR[1]), speed=speed)

    def move_up(self, run_time=0.6) -> Animation:
        """La file avance d'une place."""
        return LaggedStart(*(s.walk_along(place(k), run_time=run_time, turn_head=False, arms=False)
                             for k, s in enumerate(self.line)), lag_ratio=0.12)

    def join(self, student: Student, start: float, speed=4.8) -> Act:
        """Il revient de dehors et se met au bout de la file. `start` : son abscisse de départ, en cases."""
        self.line.append(student)
        for channel, value in dict(MOODS["neutral"], x=start * FINE, y=GROUND + DOOR[1] * FINE).items():
            student.put(channel, value)
        return student.walk_along(cell(*DOOR), cell(DOOR[0], RISE * 5), place(len(self.line) - 1), speed=speed, facing=RIGHT)

    def go_first(self, student: Student, run_time=2.4) -> Animation:
        """Un étudiant du fond passe devant les autres et prend la première place ; ils reculent d'une place."""
        self.line.remove(student)
        self.line.insert(0, student)
        way = student.walk_along(cell(-276, 60), cell(-78, -22), place(0), run_time=run_time, arms=False, facing=RIGHT)
        back = [Later(s.walk_along(place(k), run_time=0.6, turn_head=False, arms=False), 0.25 + 0.12 * (len(self.line) - 1 - k))
                for k, s in enumerate(self.line) if k]
        return AnimationGroup(way, *back)

    def swap(self, i: int, j: int, run_time=1.3) -> Animation:
        """Deux étudiants échangent leurs places : l'un passe derrière la file, l'autre devant."""
        i, j = sorted((i, j))
        front, back = self.line[i], self.line[j]
        self.line[i], self.line[j] = back, front
        a, b, out = place(i), place(j), (34 if j - i > 1 else 26) * FINE * np.array([RISE, STEP]) / np.hypot(RISE, STEP)
        t = np.linspace(0, 1, 9)[1:, None]
        bow = np.sin(PI * t) ** 0.8
        behind, before = a + (b - a) * t + out * bow, b + (a - b) * t - out * bow
        behind[:, 1] = np.minimum(behind[:, 1], GROUND + RISE * 5 * FINE)             # le mur
        return AnimationGroup(
            front.walk_along(*behind, run_time=run_time, turn_head=False, arms=False),
            back.walk_along(*before, run_time=run_time, turn_head=False, arms=False),
        )

    def above(self, k: int) -> np.ndarray:
        """Le point juste au-dessus de la tête du k-ième de la file."""
        return place(k) + (0, 101 * FINE)


class Image(Interviews):
    """
    La miniature, comme l'illustration : la file des étudiants en bleu qui monte vers le haut à gauche, chacun sa
    note à la main, et en face, à droite, le professeur, perplexe.
    """

    def construct(self):
        self.gather()
        boss = self.boss
        self.play(boss.think(write("?", 120), side=LEFT), boss.look_at(self.line[0]))
        self.cut(WHOLE["x"], height=WHOLE["height"], y=WHOLE["y"])
        self.freeze()
        self.wait(0.5)


class Video(Interviews):
    voice = Voice(HERE / "voix" / "fr")
    music = HERE / "musique.mp3"               # la même pour les deux langues

    def construct(self):
        self.gather(inside=False)
        self.welcome()
        self.company()
        self.transcripts()
        self.decide()
        self.score_only()
        self.rounds()
        self.with_replacement()
        self.first_question()
        self.archives()
        self.protocol()
        self.half_as_good()
        self.which_order()
        self.farewell(self.boss)

    # ------------------------------------------------------------ 1. Bonjour

    def welcome(self):
        boss = self.boss
        self.cut(WHOLE["x"], height=WHOLE["height"], y=WHOLE["y"])
        boss.put("turn", 0).put("look_x", 0)
        self.play(self.open_iris(center=(BOSS * FINE, 1.9)))
        self.speak("bonjour", by=boss, land=("enigme", 1.2))
        self.play(boss.wave(run_time=1.1))
        self.cue("enigme")
        self.play(boss.gesture())

    # ------------------------------------------- 2. Les étudiants de l'université

    def company(self):
        boss = self.boss
        self.speak("entreprise", by=boss)
        self.meanwhile(self.arrive())
        self.cue("stage")
        self.play(boss.gesture())
        self.cue("entretiens")
        self.play(boss.look(LEFT), boss.raise_arm("left", 120))
        self.wait(0.9)
        self.play(boss.rest())
        self.cue("un")
        self.play(boss.look_at(self.line[0]), self.line[0].jump(0.2))

    # ---------------------------------------------------- 3. Le relevé de notes

    def transcripts(self):
        """Chacun montre son relevé de notes : le carré qu'il tient à la main."""
        boss, first = self.boss, self.line[0]
        self.speak("releve", by=boss)
        self.cue("releve")
        self.play(LaggedStart(*(s.take_out() for s in self.line), lag_ratio=0.4))
        self.cue("moyenne")
        self.play(first.show(), boss.look_at(first))
        self.cue("note")
        self.play(self.muse(r"0 \le 0.5 \le 1"))

    # ----------------------------------------------- 4. Engager ou refuser

    def decide(self):
        """« Tout de suite » : à cet instant, l'image est la miniature."""
        boss, line, first = self.boss, list(self.line), self.line[0]
        self.speak("decision", by=boss, pause=0.6)
        self.play(boss.forget(), first.show(0))
        self.cue("vite")
        self.play(boss.think(write("?", 120), side=LEFT))
        # Engagé : tout s'arrête, les autres rangent leur feuille
        self.cue("oui")
        self.play(boss.thought.turn_into(write(r"\checkmark", 120), box=VERDICT), boss.nod_yes(), first.feel("happy"), first.jump(0.3))
        self.cue("stop")
        self.play(LaggedStart(*(AnimationGroup(s.put_away(), s.feel("worried"), s.look(DOWN + 0.4 * RIGHT)) for s in line[1:]), lag_ratio=0.12))
        # Refusé : il s'en va, et le suivant avance
        self.cue("non")
        self.play(
            boss.thought.turn_into(pixel_write(r"\times", zoom=3).set_fill(COLORS["red"]), box=VERDICT), boss.shake_head(),
            first.feel("worried"), first.look(DOWN + 0.4 * LEFT),
            LaggedStart(*(AnimationGroup(s.take_out(), s.feel("neutral"), s.look(RIGHT, turn=6)) for s in line[1:]), lag_ratio=0.12),
        )
        self.play(first.put_away())
        self.meanwhile(self.leave(first))
        self.refused = first
        self.cue("suivant")
        self.play(self.move_up(), boss.forget(), boss.rest())
        self.play(boss.look_at(self.line[0]))

    # ------------------------------------------- 5. Seule la note compte

    def score_only(self):
        """L'étudiant a beau parler, le professeur ne voit que le carré."""
        boss, student = self.boss, self.line[0]
        self.speak("note_seule", by=boss, land=("note", 1.6))
        self.play(self.frame_to(DUO, 1.0), student.say(r"\dots"), student.feel("happy"))
        self.play(student.wave("right", run_time=1.6), self.at("note", *self.aim(student)))
        self.cue("end")
        self.wait(0.5)

    def aim(self, student: Student) -> list[Animation]:
        """Le viseur se pose sur sa feuille, et le professeur ne regarde plus qu'elle."""
        self.focus.follow(student, "sheet", lag=0)
        sheet = student.anchor("sheet")
        return [self.focus.act(0.4, shown=1), self.boss.look(sheet_way(self.boss, sheet)), self.boss.feel("focused"), student.show()]

    # ------------------------------------------------- 6. n entretiens

    def rounds(self):
        """Il compte la file du regard : n, au moins deux."""
        boss, student = self.boss, self.line[0]
        self.speak("tours", by=boss, pause=0.4)
        self.play(self.frame_to(WHOLE, 0.9), student.hush(), student.feel("neutral"), student.show(0), self.focus.act(0.2, shown=0),
                  boss.feel("neutral"), self.muse("n"))
        self.play(LaggedStart(*(s.jump(0.14, run_time=0.4) for s in self.line), lag_ratio=0.45), boss.look(LEFT),
                  self.at("deux", boss.thought.turn_into(r"n \ge 2")))
        self.cue("connu")
        self.play(boss.nod_yes(), boss.look())

    # ---------------------------------------------- 7. Tirage avec remise

    def with_replacement(self):
        """Dehors passent les étudiants de l'université. Celui que le sort désigne entre : c'est encore le premier !"""
        boss, back = self.boss, self.refused
        self.speak("tirage", by=boss)
        self.play(boss.forget(), boss.look(LEFT))
        self.cue(self.cues["tirage"] - 0.9)
        for k, other in enumerate(self.others):
            other.put("x", (70 + 95 * k) * FINE).settle()
            self.meanwhile(other.walk_along(cell(-420, DOOR[1]), speed=4.8))
        self.play(Later(self.join(back, start=70 + 48), 0.05))
        self.play(back.take_out(0.35), back.draw_lots(0.5, max(self.cues["remise"] - self.time - 0.1, 0.8)))
        self.cue("remise")
        self.play(back.show(), back.look(RIGHT, turn=6), back.feel("happy"), boss.feel("surprised", shut=True))
        self.cue("revient")
        self.play(back.wave("right", run_time=1.5), boss.look_at(back))
        self.play(back.show(0), back.feel("neutral"), boss.feel("neutral"))

    # ------------------------------------------- 8. Le meilleur, une fois sur e ?

    def first_question(self):
        boss = self.boss
        self.best = max(self.line, key=lambda s: s.score)
        self.speak("question_1", by=boss, land=("strategie", 1.45), pause=0.9)
        self.play(boss.look(), boss.gesture())
        self.cue("strategie")
        self.play(boss.think(write("?", 120), side=LEFT), boss.look(UP + LEFT))
        self.cue("meilleur")
        self.play(self.best.shine(), self.best.jump(0.2), self.best.show(), boss.look_at(self.best))
        self.cue("proba")
        self.play(self.muse(CHANCE), boss.look())
        self.cue("end")
        self.wait(1.2)

    # ------------------------------------------------- 9. Au moins la moitié

    def archives(self):
        """Ses archives : la pile de feuilles sur son bureau. Il en tire la répartition des notes."""
        boss = self.boss
        self.speak("archives", by=boss)
        self.play(boss.forget(), self.best.shine(0), self.best.show(0), boss.look())
        self.cue("archives")
        self.play(boss.look(0.6 * LEFT + DOWN, turn=-14), boss.act(0.5, nod=-0.12))
        self.cue("loi")
        self.chart = Spread(CLASS)
        self.play(self.muse(self.chart), boss.look(UP + 0.4 * LEFT), boss.act(0.35, nod=0))
        self.play(self.chart.act(1.1, grown=1))

    def protocol(self):
        """La file reprend l'ordre du début : les profils intermédiaires d'abord. La fourchette s'élargit de passage en passage."""
        boss, chart, cursor = self.boss, self.chart, self.cursor
        self.speak("protocole", by=boss)
        self.play(boss.look())
        self.cue("excellent")                            # pas trop tôt...
        self.play(self.best.shine(), self.best.show(), boss.look_at(self.best))
        self.cue(self.cues["moyens"] - 0.8)              # ... mais après les profils intermédiaires
        self.play(self.go_first(self.line[-1], run_time=2.0), boss.look(LEFT),
                  self.at("moyens", self.best.shine(0), self.best.show(0)))
        self.play(*(s.show() for s in self.line[:3]), self.line[0].look(RIGHT, turn=6), boss.look_at(self.line[0]))

        # Le passage i
        i, middle = 2, self.line[2]
        x, y = self.above(i)
        cursor.put("x", x).put("y", y).settle()
        self.cue("tire")
        self.play(cursor.act(0.3, shown=1), middle.jump(0.2), boss.look_at(middle), *(s.show(0) for s in self.line[:3]))
        self.cue(self.cues["intervalle"] - 0.3)
        self.play(middle.turn_over(1), chart.act(0.4, window=1, lo=LOW[i], hi=HIGH[i]), *chart.name_bounds(boss.thought), boss.look(UP + 0.4 * LEFT))
        self.play(middle.wander(middle.score, run_time=max(self.cues["suites"] - self.time - 1.2, 1.5)))

        # Les a_i décroissent, les b_i croissent : du premier passage au dernier
        self.cue("suites")
        beat = (self.cues["connues"] - self.time - 0.1) / len(self.line)
        for k, student in enumerate(self.line):
            until = self.time + beat
            self.play(cursor.hop([self.above(k)], run_time=0.18), student.turn_over(1), chart.act(0.36, lo=LOW[k], hi=HIGH[k]))
            self.cue(until)
        self.cue("connues")
        self.play(boss.nod_yes(), boss.look(), cursor.act(0.2, shown=0))

    def half_as_good(self):
        boss = self.boss
        self.speak("moitie", by=boss)
        # Les notes sont tirées, chacune dans sa fourchette
        self.play(boss.forget(), LaggedStart(*(s.turn_over(0) for s in self.line), lag_ratio=0.15),
                  *(s.draw_lots(s.score, 1.6, LOW[k], HIGH[k]) for k, s in enumerate(self.line)))
        self.cue("moitie")
        formula = write(HALF)
        self.play(self.muse(formula))
        self.cue("max")
        self.play(boss.thought.highlight(formula[-4:]), self.best.shine(), self.best.jump(0.2), boss.look_at(self.best))
        self.speak("mieux", by=boss)
        self.cue("mieux")
        self.play(boss.thought.turn_into(BETTER), boss.look())
        self.cue("end")
        self.wait(1.0)

    # ------------------------------------------- 10. Dans quel ordre ?

    def which_order(self):
        """Il range la file comme il veut : il ne connaît que les fourchettes. L'ordre où elle s'arrête ne dit rien."""
        boss = self.boss
        self.speak("ordre", by=boss, pause=0.6)
        self.play(boss.forget(), self.best.shine(0), LaggedStart(*(s.turn_over(1) for s in self.line), lag_ratio=0.12))
        self.cue("ordre")
        self.play(boss.look(LEFT), boss.raise_arm("left", 120))
        self.play(self.swap(0, 2))
        self.play(self.swap(1, 5))
        self.play(self.swap(3, 4), boss.rest())
        self.cue("optimal")
        self.play(boss.look(), boss.nod_yes(), boss.feel("happy", shut=True))
        self.cue("question")
        self.play(boss.think(write("?", 120), side=LEFT), boss.feel("neutral"), boss.look(LEFT))
        self.cue("pour")
        self.play(self.muse(r"\max\, \mathbb{E}[\checkmark] \;?"), boss.look())
        self.cue("end")


def sheet_way(who: Character, spot) -> np.ndarray:
    """La direction du regard vers une feuille."""
    gap = np.asarray(spot)[:2] - who.face()[:2]
    return np.append(gap / np.hypot(*gap), 0)


class VideoEN(Video):
    """
    La même vidéo, image pour image, avec la bande son anglaise : les deux récits ont les mêmes durées et les mêmes
    repères (enigmanim/outils/accorde.py), et la bouche du professeur suit le français dans les deux.
    """
    voice = Voice(HERE / "voix" / "en", lips=HERE / "voix" / "fr")


if __name__ == "__main__":
    make_video(Video, VideoEN, Image)
