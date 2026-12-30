"""
Une petite troupe de théâtre en 8-bit, pour manim (la version de 3b1b, manimgl) : ce qui dessine et joue les vidéos.

    from enigmanim import *

    theme        la grille et les couleurs
    sprites      des images en pixels, et des rectangles à la case près : tout en est fait
    pixelfont    l'écriture, case par case (glyphes.py : le dessin des signes)
    puppet       la mécanique : Puppet (objet articulé) et Act (action)
    atelier      dessiner en gros pixels (Art), et des marionnettes toutes faites : Sprite, Prop, Sign, Dots
    costume      le dessin des personnages : corps, bras, yeux, bouche
    character    les personnages : leurs articulations, leur posture, leur voix ; le professeur (Teacher), un enfant (Child)
    actions      ce qu'ils savent faire : marcher, saluer, parler, penser...
    bubble       les bulles de parole et de pensée, les cadres
    counter      un nombre qui défile
    niveaux      les décors
    objets/      les objets de chaque énigme
    voice        le récit, enregistré phrase par phrase
    music        la musique de fond
    film         le retour en arrière
    stage        la scène : voix, repères de temps, cadrages, début et fin
    pixels       chaque image remise au net sur la grille
    render       fabriquer une vidéo : l'image, les deux bandes son, la miniature (make_video)
    engine       ce qui change d'une version de manimgl à l'autre
    outils/      des programmes à lancer : enregistrer les voix, les accorder, composer la musique
"""
from manimlib import *

from .actions import *
from .atelier import *
from .bubble import *
from .character import *
from .counter import *
from .engine import *
from .niveaux import *
from .pixelfont import *
from .puppet import *
from .render import make_video
from .sprites import Tiles
from .stage import *
from .theme import *
from .voice import *
