"""
Rien sur la ligne : vider une ligne de ses jetons, avec des actions données.

    python video.py                      la vidéo, ses deux bandes son et sa miniature, dans videos/
    python video.py miniature            la miniature seulement
    manimgl video.py Video               une répétition, dans une fenêtre

Tout se passe au casino. Le professeur est derrière la table : il dit bonjour (c'est la miniature), les piles de jetons fondent,
et la partie commence. Il pose et retire les jetons, et les formules s'affichent à côté de lui. Pour la grille des dernières
questions, la caméra tourne autour de la table ; elle revient à la fin.

Le récit est dans voix/, une phrase par fichier, et l'image se cale toute seule sur la voix : aucun instant n'est écrit ici.
Rien n'est écrit à l'image dans une langue : des jetons, des cases, des lettres et les formules de l'énoncé. Tout se mesure en
cases (`FINE`) depuis le milieu de la table ; la ligne aussi se compte en cases (0, 1, 2...).
"""
from pathlib import Path

from enigmanim import *
from enigmanim.objets.jetons import CasinoTable, Row

HERE = Path(__file__).resolve().parent

PROF = (-186, -23)                # le professeur, derrière la table
FACE = (PROF[0] * FINE, (PROF[1] + 76) * FINE)             # son visage : l'iris s'ouvre et se ferme là

# Deux cadrages (x, y, hauteur), où une case fait un nombre entier de pixels : CLOSE, celui de la miniature, juste devant le
# professeur ; et VIEW, plus large, où la place à droite est pour les formules
CLOSE = ((PROF[0] + 6) * FINE, -18 * FINE, 216 * FINE)
VIEW = (0, 0, 270 * FINE)
PILES = (-5, (11, 9, 4, 5, 4, 4, 3, 2))        # au début, à partir de la case -5 : les piles de l'illustration, deux fois moins hautes
SLATE = (51, 67)                  # le milieu des formules, à côté du professeur
ALONE = (0, 64)                   # ... et au-dessus de la grille, quand il n'est plus là
WIDEST = 344                      # une formule plus large que ça s'écrit en petits signes
LAMP = CLOSE[0] / FINE / 3        # la lampe est au-dessus de ce qu'on regarde

# Les formules de l'énoncé
GENERIC = r"A \triangleq (a_0, \dots, a_k) \longleftrightarrow (a'_0, \dots, a'_k)"
SAMPLE = r"A \triangleq (1, 0, 2) \longleftrightarrow (0, 3, 1)"
Q1 = r"A \triangleq (1,3,1,0,0) \longleftrightarrow (0,2,1,1,2)", r"B \triangleq (0,0) \longleftrightarrow (1,1)"
ZEROS = r"(0, \dots, 0) \longleftrightarrow (a'_0, \dots, a'_k)"
Q3 = r"A \triangleq (1,0,0,0) \longleftrightarrow (0,1,1,1)", r"B \triangleq (0,0) \longleftrightarrow (1,1)"
Q4 = r"A \triangleq (1,0,0,0,0,0) \longleftrightarrow (0,1,1,1,1,1)", r"B \triangleq (0,0,0) \longleftrightarrow (1,1,1)"
POLY = r"A(X) \triangleq \sum_{j=0}^{k} (a'_j - a_j)\, X^{j}"
IFF, WHAT = r"\checkmark \iff", r"\checkmark \iff \;?"
IDEAL = r"X^m \in \big(A_1(X), \dots, A_r(X)\big)"
COPRIME = r"\big(A_1(0), \dots, A_r(0)\big) = 1"            # « premiers entre eux » : ni « pgcd » ni « gcd », qui sont d'une langue
Q7 = (r"P(X),\;\; Q(X)", r"(0, \dots, 0) \longleftrightarrow (p_0, \dots, p_d)", r"\big(P(0), Q(0)\big) = 1",
      r"\{p_d, q_e\} \cap \{\pm 1\} \neq \varnothing", r"\checkmark \iff \mathrm{Res}(P, Q) = \pm 1")
Q8_P = r"p_0 \le p_1 \le \cdots \le p_d", r"0 \le p_0 \le \cdots \le p_d", r"0 \le p_0 \le \cdots \le p_d,\;\; p_d > 1"
Q8_Q = r"q_0 \le q_1 \le \cdots \le q_e", r"q_0 \le \cdots \le q_e \le 0", r"q_0 \le \cdots \le q_e = -1"
Q8_GAME = r"P(X),\;\; 1 + X\,Q(X) \;:\;\; \crossmark"
Q9_A, Q9_B = r"a = (1, 0, \dots, 0) \in \{0,1\}^{q+1}", r"b = (0, \dots, 0) \in \{0,1\}^{p}"
Q9 = r"A \triangleq a \longleftrightarrow 1 - a", r"B \triangleq b \longleftrightarrow 1 - b"
MATRIX = (r"A \triangleq \begin{bmatrix} a_{00} & \cdots & a_{0k} \\ \vdots & \ddots & \vdots \\ a_{k0} & \cdots & a_{kk}"
          r"\end{bmatrix} \longleftrightarrow \begin{bmatrix} a'_{00} & \cdots & a'_{0k} \\ \vdots & \ddots & \vdots \\"
          r" a'_{k0} & \cdots & a'_{kk} \end{bmatrix}")
Q11 = ((r"A \triangleq \begin{bmatrix} 0 & 0 & \cdots & 0 \\ 1 & 0 & \cdots & 0 \end{bmatrix} \longleftrightarrow"
        r"\begin{bmatrix} 1 & 1 & \cdots & 1 \\ 0 & 0 & \cdots & 0 \end{bmatrix}"),
       r"B \triangleq \begin{bmatrix} 0 & \cdots & 0 \end{bmatrix} \longleftrightarrow \begin{bmatrix} 1 & \cdots & 1 \end{bmatrix}")


def lines(*formulas: str) -> Mobject:
    """Des formules l'une sous l'autre, alignées à gauche ; en petits signes si l'une d'elles est trop large."""
    big = [write(f) for f in formulas]
    if max(f.wide for f in big) > WIDEST:
        big = [write(f, 50) for f in formulas]
    return big[0] if len(big) == 1 else stack(*big, gap=9, left=True)


def casino() -> tuple[Level, Teacher, CasinoTable, Row]:
    """La salle, le professeur qui nous accueille les bras ouverts, sa table, et sur la ligne de cases les piles de jetons."""
    prof = Teacher(x=PROF[0] * FINE, y=PROF[1] * FINE, left_arm=75, right_arm=75, smile=1)
    first, piles = PILES
    row = Row(labels=1, first=first, **{Row.key(first + k): n for k, n in enumerate(piles)})
    return Level("casino", at=3), prof, CasinoTable(lamp=LAMP), row           # at : les fleurs du mur, bien placées autour de lui


class Image(Stage):
    """La miniature : le professeur derrière la table du casino, et les piles de jetons sur la ligne de cases."""

    def construct(self):
        self.add(*casino())
        self.cut(CLOSE[0], height=CLOSE[2], y=CLOSE[1])
        self.freeze()
        self.wait(0.5)


class Video(Stage):
    voice = Voice(HERE / "voix" / "fr")
    music = HERE / "musique.mp3"               # la même pour les deux langues

    def construct(self):
        self.gather()
        self.welcome()
        self.the_line()
        self.the_action()
        self.the_rules()
        self.question_1()
        self.question_2()
        self.question_3()
        self.question_4()
        self.question_5()
        self.question_6()
        self.question_7()
        self.question_8()
        self.question_9()
        self.question_10()
        self.question_11()
        self.your_turn()

    # ------------------------------------------------------------ la troupe

    def gather(self):
        self.room, self.prof, self.view, self.row = casino()
        self.slate: Slate | None = None
        self.slate_at = SLATE
        self.add(self.room, self.prof, self.view, self.row)

    # --- les formules

    def show(self, *formulas: str | Mobject, run_time: float = 0.4) -> Animation:
        """Le cadre des formules s'ouvre, ou change de contenu ; son milieu ne bouge pas."""
        content = formulas[0] if isinstance(formulas[0], Mobject) else lines(*formulas)
        x, middle = self.slate_at

        def foot(slate, tall):
            return FINE * round(middle - tall / FINE / 2) - Slate.TAIL

        if self.slate is None:
            self.slate = Slate(content, x=x * FINE)
            self.slate.put("y", foot(self.slate, self.slate.value("tall"))).settle()
            self.add(self.slate)
            return self.slate.open(run_time)
        _, tall = self.slate._room_for(content)
        y = foot(self.slate, tall)                                    # il bouge en même temps qu'il grandit ou rétrécit
        return self.slate.turn_into(content, run_time, y=[(0.45, y)] if tall > self.slate.value("tall") else [(0.5, BACK), (1, y)])

    def unshow(self) -> Animation:
        old, self.slate = self.slate, None
        return old.close() if old is not None else Wait(0.01)

    # --- les jetons

    def deal(self, *moves: Animation, run_time: float = 0.8) -> Animation:
        """Le professeur tend le bras au-dessus de la table, le temps de ces mouvements de jetons."""
        whole = run_time + 0.3
        arm = self.prof.act(whole, right_arm=[(0.13 / whole, 75), (1 - 0.18 / whole, 75), (1, 0)])
        return AnimationGroup(arm, Later(AnimationGroup(*moves), 0.1))

    def set_up(self, a: tuple, b: tuple = (), names: int = 1) -> list[Animation]:
        """
        Deux actions sur la table : `a` et `b` = (première case, une suite). Un cadre jaune autour des cases de chacune, son
        nom dessous, et les jetons de sa suite.
        """
        row, out = self.row, []
        row.put("labels", 0).put("names", 0)
        for k, one in zip("ab", (a, b)):
            if one:
                first, piles = one
                row.put(f"win{k}", 0)
                out.append(row.frame(first, first + len(piles) - 1, k, 0.05))
        return [*out, row.act(0.05, names=names)]

    def swap(self, *sides: tuple, run_time: float = 0.9) -> Animation:
        """Les piles changent, action par action : (première case, la nouvelle suite)."""
        return self.deal(*(self.row.set(first, piles, run_time) for first, piles in sides), run_time=run_time)

    def sweep(self) -> list[Animation]:
        """La table redevient vide."""
        row = self.row
        moves = [row.frame(None, k=k, run_time=0.05) for k in "ab"] + [row.act(0.05, names=0, labels=0)]
        if any(row.value(row.key(i)) > 0 for i in row.CELLS):
            moves.append(self.deal(row.clear(0.45), run_time=0.45))
        return moves

    # ------------------------------------------------------------ 1. Bonjour

    def welcome(self):
        prof = self.prof
        self.cut(CLOSE[0], height=CLOSE[2], y=CLOSE[1])
        prof.put("left_arm", 0).put("right_arm", 0)
        self.play(self.open_iris(center=FACE))
        self.speak("bonjour", by=prof, land=("enigme", 1.2))
        self.play(prof.wave(run_time=1.1))
        self.cue("enigme")
        self.play(prof.act(0.45, left_arm=75, right_arm=75))          # « voici » : il ouvre les bras, comme sur la miniature

    # ---------------------------------------------------- 2. La règle du jeu

    def the_line(self):
        prof, row = self.prof, self.row
        self.speak("ligne", by=prof, pause=0.5)
        self.play(row.melt(0.9), prof.feel("neutral"), Later(prof.rest(), 0.5))         # la ligne se vide
        self.cue("jeton")
        self.play(prof.look(DOWN))
        self._wait_until(self.cues["jeton"] + 0.6)
        self.play(self.swap((0, (1,)), run_time=0.9))
        self.play(prof.look())
        self.cue("but")
        self._wait_until(self.cues["but"] + 0.6)
        self.play(self.swap((0, (0,)), run_time=0.8))                 # plus rien sur la ligne
        self.cue("actions")
        self.play(prof.gesture(1.1))

    def the_action(self):
        """Un exemple suffit : ses deux suites, trois cases consécutives, et les jetons qui changent."""
        prof, row = self.prof, self.row
        self.speak("action", by=prof)
        self.play(self.swap((1, (2, 1, 3)), run_time=0.7), prof.look(DOWN), self.view.act(1.0, lamp=0),
                  self.shot(VIEW[0], height=VIEW[2], y=VIEW[1], run_time=1.0))           # on recule : il faut de la place pour les formules
        row.put("first", -2)
        self.cue("suites")
        self.play(self.show(SAMPLE), prof.look(RIGHT), prof.raise_arm("right", 120))
        text = self.slate.content
        self.cue("fenetre")
        self.play(row.frame(-2, 0, run_time=0.05), prof.rest(), prof.look(DOWN))
        self.play(row.act(0.9, loa=1, hia=3))                         # le cadre se pose sur trois cases consécutives
        self.cue("retire")
        self.play(self.slate.highlight(text[2:9], 0.4), self.swap((1, (1, 1, 1)), run_time=1.0))
        self.cue("ajoute")
        self.play(self.slate.highlight(text[10:17], 0.4), self.swap((1, (1, 4, 2)), run_time=1.1))
        self.play(prof.look())

    def the_rules(self):
        prof, row = self.prof, self.row
        self.speak("regle", by=prof)
        self.cue("assez")
        self.play(row.act(0.6, loa=3, hia=5), prof.look(DOWN))      # là, il manque des jetons
        spot = row.spot(5, 44)
        cross = Sign(r"\times", "red", zoom=2, x=spot[0], y=spot[1])
        self.add(cross)
        self.play(cross.pop(0.35), prof.look(), prof.shake_head(run_time=0.9))
        self.cue("sens")                                              # le même échange, à l'envers
        self.play(cross.vanish(0.15), row.act(0.4, loa=1, hia=3), prof.look(DOWN))
        self.remove(cross)
        self.play(self.swap((1, (1, 1, 1)), run_time=0.7))
        self.play(self.swap((1, (2, 1, 3)), run_time=0.7), prof.look())

    # ------------------------------------------------------- 4. Les questions

    def pair(self, name: str, cue: str, formulas, a, b, back: bool = True):
        """
        Une question sur deux actions données : leurs formules, puis les deux sur la table, qui passent d'un côté à l'autre.
        a, b : (première case, un côté, l'autre côté).
        """
        prof = self.prof
        self.speak(name, by=prof, pause=0.6)
        self.play(*self.sweep(), self.unshow(), prof.look())
        self.cue(cue)
        self.play(self.show(*formulas), prof.look(RIGHT), *self.set_up(a[:2], b[:2]))
        sides = lambda k: [(one[0], one[k]) for one in (a, b)]
        self.play(self.swap(*sides(1), run_time=0.7), prof.look(DOWN))
        self._wait_until(self.cues["end"] + 0.1)
        self.play(self.swap(*sides(2), run_time=0.9))
        if back:
            self.wait(0.35)
            self.play(self.swap(*sides(1), run_time=0.9))
        self.play(prof.look())

    def question_1(self):
        self.pair("q1", "a", Q1, (-2, (1, 3, 1, 0, 0), (0, 2, 1, 1, 2)), (5, (0, 0), (1, 1)))

    def question_2(self):
        prof = self.prof
        self.speak("q2", by=prof, pause=0.5)
        self.play(*self.sweep(), self.unshow())
        self.cue("q2")
        self.play(prof.gesture(1.0))
        self.cue("zeros")
        self.play(*self.set_up((1, (0, 0, 0, 0)), names=0), prof.look(DOWN))
        self._wait_until(self.cues["zeros"] + 1.7)
        self.play(self.show(ZEROS), prof.look(RIGHT), prof.raise_arm("right", 120))
        self.play(self.slate.highlight(self.slate.content[0:7], 0.5))
        self.cue("end")
        self.play(self.swap((1, (2, 1, 3, 1)), run_time=1.0), prof.look(DOWN))

    def question_3(self):
        self.pair("q3", "q3", Q3, (-2, (1, 0, 0, 0), (0, 1, 1, 1)), (4, (0, 0), (1, 1)))

    def question_4(self):
        self.pair("q4", "q4", Q4, (-2, (1, 0, 0, 0, 0, 0), (0, 1, 1, 1, 1, 1)), (5, (0, 0, 0), (1, 1, 1)))

    def question_5(self):
        prof, row = self.prof, self.row
        self.speak("q5", by=prof, pause=0.6)
        self.play(*self.sweep(), self.unshow(), prof.look())
        self.play(*self.set_up((0, (1, 0, 0, 0)), names=0), self.swap((0, (1, 0, 0, 0)), run_time=0.3))
        self.cue("polynome")                                          # les deux côtés d'une action, puis leur différence
        self.play(self.show(GENERIC), prof.look(RIGHT), prof.raise_arm("right", 120))
        self._wait_until(self.cues["polynome"] + 1.4)
        self.play(self.show(stack(lines(GENERIC), lines(POLY), gap=9, left=True)))
        self.play(row.act(0.05, labels=1, powers=1))                  # à la case j, la puissance j de X
        self.cue("coef")
        self.play(self.swap((0, (0, 1, 1, 1)), run_time=1.1), prof.look(DOWN))
        self.signs = [Sign(text, color, x=row.spot(i, 0)[0], y=row.spot(i, 44)[1])
                      for i, (text, color) in enumerate((("-1", "red"), *[("+1", "green")] * 3))]
        self.add(*self.signs)
        self.play(LaggedStart(*(one.pop(0.3) for one in self.signs), lag_ratio=0.35), prof.look())
        self.cue("montrez")
        self.play(*(one.vanish(0.2) for one in self.signs))
        self.remove(*self.signs)
        self.play(*self.sweep(), row.act(0.05, powers=0), self.show(IFF), prof.look(RIGHT))
        self.cue("cote")
        self.play(self.show(IFF, ZEROS), *self.set_up((1, (0, 0, 0, 0)), names=0))
        self.play(self.swap((1, (2, 1, 3, 1)), run_time=1.0), prof.look(DOWN))
        self.cue("ideal")
        self.play(self.show(IFF, ZEROS, IDEAL), prof.look(RIGHT), prof.raise_arm("right", 120))
        self.play(prof.look())

    def question_6(self):
        prof, row = self.prof, self.row
        self.speak("q6", by=prof, pause=0.6)
        self.play(*self.sweep(), self.unshow(), prof.look())
        self.cue("q6")                                                # le coefficient constant : la case de X puissance zéro
        self.play(row.act(0.05, labels=1, powers=1), row.frame(0, 0), prof.look(DOWN))
        self._wait_until(self.cues["q6"] + 0.9)
        self.play(self.show(COPRIME), prof.look(RIGHT), prof.raise_arm("right", 120))
        self.cue("forte")
        self.play(self.show(COPRIME, WHAT), prof.rest(), prof.look())
        self.play(prof.gesture(1.2))

    def question_7(self):
        prof, row = self.prof, self.row
        self.speak("q7", by=prof, pause=0.6)
        self.play(*self.sweep(), row.act(0.05, powers=0), self.unshow(), prof.look())
        self.cue("pq")
        self.play(self.show(Q7[0]), *self.set_up((-1, (0, 0, 0)), (4, (1, 0, 1)), names=2), prof.look(DOWN))
        self.play(self.swap((4, (1, 0, 1)), run_time=0.5))
        self.cue("positif")                                           # d'un côté rien, de l'autre des jetons
        self.play(self.show(*Q7[:2]), self.swap((-1, (1, 2, 1)), run_time=1.1))
        self.cue("premiers")
        self.play(self.show(*Q7[1:3]), prof.look(RIGHT), prof.raise_arm("right", 120))
        self.cue("dominant")
        self.play(self.show(*Q7[1:4]))
        self.play(prof.rest(), prof.look())
        self.cue("resultant")
        self.play(self.show(*Q7[2:]), prof.gesture(1.2))
        self.cue("end")
        self.play(self.slate.pulse())

    def question_8(self):
        prof, row = self.prof, self.row
        self.speak("q8", by=prof, pause=0.6)
        self.play(*self.sweep(), self.unshow(), prof.look())
        self.cue("croissants")
        self.play(self.show(Q8_P[0], Q8_Q[0]), prof.look(RIGHT))
        self.play(row.act(0.05, labels=1, powers=1), self.swap((0, (1, 1, 2, 3)), run_time=1.0), prof.look(DOWN))      # un escalier
        self.cue("signes")
        self.play(self.show(Q8_P[1], Q8_Q[1]), prof.look(RIGHT))
        self.cue("dominants")
        self.play(self.show(Q8_P[2], Q8_Q[2]), prof.raise_arm("right", 120))
        self.cue("jeu")
        self.play(prof.rest(), prof.look())
        self._wait_until(self.cues["jeu"] + 0.8)
        self.play(self.show(Q8_P[2], Q8_Q[2], Q8_GAME))
        self.play(prof.gesture(1.2))

    def question_9(self):
        prof, row = self.prof, self.row
        self.speak("q9", by=prof, pause=0.6)
        self.play(*self.sweep(), row.act(0.05, powers=0), self.unshow(), prof.look())
        a, b = (-2, (1, 0, 0, 0, 0), (0, 1, 1, 1, 1)), (5, (0, 0), (1, 1))
        self.cue("a")
        self.play(self.show(Q9_A), *self.set_up(a[:2]), prof.look(DOWN))
        self.play(self.swap(a[:2], run_time=0.5))
        self.cue("b")
        row.put("lob", 5).put("hib", 6)
        self.play(self.show(Q9_A, Q9_B), row.frame(5, 6, "b", 0.05), row.act(0.05, names=1))
        self.cue("actions")
        self.play(self.show(*Q9), self.swap((a[0], a[2]), (b[0], b[2]), run_time=1.0))
        self.cue("divise")
        self.play(self.show(*Q9, r"\checkmark \iff p \mid q"), prof.look(RIGHT))
        self.play(prof.look(), prof.gesture(1.2))

    def question_10(self):
        prof, view = self.prof, self.view
        self.speak("q10", by=prof, pause=0.6)
        self.play(*self.sweep(), self.unshow(), prof.look())
        self.cue("grille")                                            # d'autres rangées s'ouvrent, la caméra tourne
        self.play(view.act(1.6, grid=1, **view.GRILLE))
        self.slate_at = ALONE
        self.remove(self.room, prof, self.row)                      # la grille les cache
        self.cue("origine")
        self._wait_until(self.cues["origine"] + 0.9)
        self.play(view.act(0.45, s0=[(1, 1, linear)]))
        x, y = view.spot(0, 0)
        self.zero = zero = Slate("(0, 0)", x=x, y=y + 22 * FINE - Slate.TAIL)
        self.add(zero)
        self._wait_until(self.cues["origine"] + 1.9)
        self.play(zero.open(0.35))
        self.cue("tableaux")
        self._wait_until(self.cues["tableaux"] + 0.9)
        self.play(self.show(MATRIX))
        self.cue("condition")
        self.play(self.show(MATRIX, WHAT))

    def question_11(self):
        view = self.view
        self.speak("q11", pause=0.6)
        self.play(self.unshow(), self.zero.close())
        self.cue("q11")
        self.play(self.show(*Q11), view.act(0.05, fa=1, fb=1))
        left, right = ({"s0": 1, **{f"s{k}": 0 for k in range(1, 8)}}, {"s0": 0, **{f"s{k}": 1 for k in range(1, 8)}})
        fall = lambda state: view.act(0.7, **{name: [(1, n, linear)] for name, n in state.items()})
        self._wait_until(self.time + 0.5)
        self.play(fall(right))
        self.cue("resoluble")
        self.wait(0.3)
        self.play(fall(left))

    # --------------------------------------------------- 5. À vous de jouer

    def your_turn(self):
        """La grille se referme, la caméra revient devant le professeur, et il remet en place le jeton du départ."""
        prof, view, row = self.prof, self.view, self.row
        self._wait_until(self.cues["end"] + 1.0)                      # le temps de lire les deux dernières actions
        view.put("fa", 0).put("fb", 0)
        self.play(self.unshow(), view.act(0.3, s0=[(1, 0, linear)]))
        self.add(self.room, prof, view, row)                          # dans l'ordre : la salle est derrière la table
        row.put("labels", 0).put("first", PILES[0])
        prof.put("smile", 1)
        self.play(view.act(1.4, grid=0, lamp=LAMP, **view.FACE), self.shot(CLOSE[0], height=CLOSE[2], y=CLOSE[1], run_time=1.4))
        self.play(row.act(0.05, labels=1))
        self.farewell(prof, self.swap((0, (1,)), run_time=0.7), hold=0, at=FACE)


class VideoEN(Video):
    """La même image, avec la voix anglaise ; les bouches suivent la voix française, à laquelle l'anglaise est accordée."""
    voice = Voice(HERE / "voix" / "en", lips=HERE / "voix" / "fr")


if __name__ == "__main__":
    make_video(Video, VideoEN, Image)
