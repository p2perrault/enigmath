# enigmanim : les vidéos en 8-bit

La bibliothèque qui dessine et joue les vidéos des énigmes : `from enigmanim import *`.

Chaque énigme a son script, avec ses voix et sa musique :

```
public/enigmas/0008-three-children-ages/manim/
    video.py          la scène, et de quoi fabriquer la vidéo
    musique.mp3       sa musique de fond
    voix/             textes.py (le texte de chaque phrase), fr/ et en/ (les sons, et l'instant de chaque repère)
    videos/           ce que le script fabrique (git l'ignore)
```

## Fabriquer une vidéo

```
pip install -e .                                          une fois, à la racine du repo : pour trouver enigmanim
pip install -r enigmanim/requirements.txt          manimgl, et de quoi composer la musique ; il faut aussi ffmpeg

cd public/enigmas/0008-three-children-ages/manim
python video.py                                           la vidéo, ses deux bandes son et sa miniature
python video.py 3840x2160                                 la vidéo en 4K
python video.py miniature                                 seulement la miniature
```

On obtient, dans `videos/`, `0008-three-children-ages.mp4` (1080p, 60 images par seconde, avec les deux bandes son dedans, la
française par défaut), les deux bandes son `..._fr.wav` et `..._en.wav`, et la miniature en `.png` (4K). Compter un peu plus de deux
minutes de calcul par minute de vidéo, sur un ordinateur à deux cœurs.

Pour répéter une scène dans une fenêtre, sans le son : `manimgl video.py Video`. `VideoEN` est la même avec la voix anglaise, et
`Image` la miniature.

Testé sous Linux avec les deux versions de manimgl : 1.7.2, celle de pip (OpenGL ; sur une machine sans écran, écrire
`xvfb-run -a python video.py`), et celle de GitHub (WebGPU).

## Écrire une scène

Tout ce qu'on voit est posé sur une grille de cases fixées au monde : une case mesure `FINE` unités, et un pixel du dessin en fait
trois. Les longueurs des scènes s'écrivent en cases.

```python
from enigmanim import *

class Essai(Stage):
    voice = Voice("voix/fr")                            # une phrase par fichier : ici, celles de l'énigme 1

    def construct(self):
        prof = Teacher(x=-3)
        eleve = Character("S", "red", x=3)
        self.add(Level("freudenthal"), prof, eleve)
        self.cut(0, height=11, y=2.5)                   # le cadrage : x, hauteur, y

        self.speak("bonjour", by=prof)                  # il parle, et sa bouche suit sa voix
        self.cue("enigme")                              # attend ce mot-là
        self.play(prof.wave(), eleve.look_at(prof))
        self.speak("somme", by=prof)                    # « À Sofiane, je confie la somme de ces deux nombres. »
        self.play(prof.walk_to(-1), self.at("somme", eleve.think("x + y")))
        self.play(eleve.nod_yes(), prof.rest())
```

Dans `public/enigmas/0001-freudenthal/manim`, `manimgl essai.py Essai -w` en fait une vidéo.

Les personnages savent marcher, saluer, sauter, réfléchir, hausser les épaules, parler, penser (`actions.py`). Un objet est une
marionnette (`Puppet`) : des pièces accrochées à des articulations, des canaux (des nombres : un angle, une hauteur...), et des
actions qui font varier ces canaux. Les objets de chaque énigme sont dans `objets/`, et les décors dans `niveaux.py`. La liste des
modules est dans `__init__.py`.

## Changer quelque chose

**Un dessin.** Les personnages au repos et la prairie sont des images : `sprites/*.png`, à retoucher dans n'importe quel éditeur de
pixels. Le reste est dessiné dans le code, pixel par pixel (`atelier.py`), avec les couleurs de `theme.py`.

**Une phrase.** Changer le texte dans `voix/textes.py`, puis, à la racine du repo (ici, la phrase `q3` de l'énigme 5) :

```
pip install supertonic faster-whisper soundfile
python enigmanim/outils/fabrique.py 5 fr q3        enregistre cette phrase (voix de synthèse) et repère ses mots
python enigmanim/outils/fabrique.py 5 en q3
python enigmanim/outils/accorde.py 5 q3            donne aux deux langues les mêmes durées et les mêmes repères
```

Il reste à relancer `video.py` : l'image suit la voix toute seule, et la musique est recomposée si la durée change.

**La voix.** Pour mettre la sienne : un fichier par phrase dans `voix/prises/fr` (en `.wav` ou en `.flac`, nommés comme dans
`textes.py`), puis `fabrique.py 5 fr --garde`, qui garde les sons et ne fait que les repères, et `accorde.py 5`.
