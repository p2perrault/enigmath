Voici les étapes à suivre pour soumettre votre énigme :

## 1. Édition de l’énigme

Commencez par éditer le fichier `/enigmas/2026-01-02-freudenthal/text.tex`.

Vous pouvez aussi :
- inclure une image optionnelle au format 1024×1024 associée à l’énigme à l’emplacement `/enigmas/2026-01-02-freudenthal/image.png`. Cette image sera entièrement retravaillée lors de la publication afin d’assurer la cohérence avec le style visuel de la plateforme. 
- inclure du code Python :
    - `1.py` pour la question 1,
    - `2.py` pour la question 2, etc.
    - si plusieurs fichiers de code correspondent à une même question, utilisez par exemple `2a.py`, `2b.py` pour la question 2.

Dans le fichier `.tex`, le code Python doit être inclus avec la syntaxe suivante :

```latex
\begin{lstlisting}
(*@\codeheader{\currfiledir/1.py}@*)
(*@ @*)
\end{lstlisting}
\vspace{-.455cm}
\lstinputlisting{\currfiledir/1.py}
```
Pour chaque question, n’oubliez pas de spécifier les indices de **difficulté** et d’**exigence en calcul** (valeurs $x$ comprises entre 0 et 5) à l’aide de `\indicators{DIFFICULTE}{EXIGENCE_CALCUL}`.
Ces indices sont affichés avec les symboles suivants :

- $\text{🌶️}^{\color{red}x}$ : **indice de difficulté** (avec $x \in [0,5]$)
- $\text{💻}^{\color{blue}x}$ : **indice d’exigence en calcul** (avec $x \in [0,5]$)

## 2. Renommage du dossier

Une fois l’énigme éditée, vous pouvez renommer le dossier `2026-01-02-freudenthal`.

Pour de bonnes pratiques, limitez-vous aux caractères suivants :
- lettres (`a–z`, `A–Z`)
- chiffres (`0–9`)
- tirets (`-`)

Commencez chaque nom de dossier par la date au format ISO `YYYY-MM-DD`.

## 3. Titre et tags

Modifiez le titre de l’énigme, votre nom, et la date dans le fichier `.tex`.

Ajoutez des tags en haut du fichier pour catégoriser l’énigme, par exemple :

```latex
% logique épistémique
% arithmétique
\mysection{TITRE DE L'ÉNIGME}{NOM DE L'AUTEUR}{DATE}
```

La date doit être écrite au format « jour mois année » (par exemple : 2 janvier 2026).

## 4. Références

Incluez des références relatives à l’énigme dans la sous-section :

```latex
\subsection*{Notes et références}
```

Citez vos sources en ajoutant la ligne suivante dans le fichier `.tex` :

```latex
\bibliography{\currfiledir/sources.bib}
```

## 5. **Compilation**

Revenez dans le dossier racine parent et modifiez `main.tex`, en mettant à jour la ligne :

```latex
\input{enigmas/2026-01-02-freudenthal/text.tex}
```

afin d’inclure la version correcte de votre énigme.

Utilisez **Overleaf** (avec lualatex) ou lancez les commandes suivantes dans votre terminal :

```bash
lualatex main
bibtex main
lualatex main
lualatex main
```

Cela générera votre `main.pdf`. 

Zippez le dossier de votre énigme (pas besoin d'y inclure le pdf) et envoyez-le par mail à **contact.enigmath@proton.me**.