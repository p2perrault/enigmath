Here are the steps to follow to submit your puzzle:

## 1. Editing the puzzle

Start by editing the file `/enigmas/2026-01-02-freudenthal/text.tex`.

You can also:
- include an optional 1024×1024 image associated with the puzzle `/enigmas/2026-01-02-freudenthal/image.png`. This image will be fully reworked during publication to ensure consistency with the visual style of the platform.
- include Python code:
  - `1.py` for question 1,
  - `2.py` for question 2, etc.
  - if multiple code files correspond to the same question, use for example `2a.py`, `2b.py` for question 2.

In the `.tex` file, Python code must be included using the following syntax:

```latex
\begin{lstlisting}
(*@\codeheader{\currfiledir/1.py}@*)
(*@ @*)
\end{lstlisting}
\vspace{-.455cm}
\lstinputlisting{\currfiledir/1.py}
```
For each question, make sure to specify the **difficulty** and **computational requirement** indices (values of $x$ between 0 and 5) using `\indicators{DIFFICULTY}{COMPUTATIONAL_REQUIREMENT}`.  
These indices are displayed with the following symbols:

- 🌶️^{x} : **difficulty index** (with $x \in [0,5]$)
- 💻^{x} : **computational requirement index** (with $x \in [0,5]$)

## 2. Renaming the folder

Once the puzzle has been edited, you may rename the folder `2026-01-02-freudenthal`.

For best practices, use only the following characters:
- letters (`a–z`, `A–Z`)
- numbers (`0–9`)
- hyphens (`-`)

Start each folder name with the ISO date in the format `YYYY-MM-DD`.

## 3. Title and tags

Edit the puzzle title, your name, and the date in the `.tex` file.

Add tags at the top of the file to categorize the puzzle, for example:

```latex
% epistemic logic
% arithmetic
\mysection{PUZZLE TITLE}{AUTHOR NAME}{DATE}
```

The date must be written as “Month day, year” (e.g. January 2, 2026).

## 4. References

Include references related to the puzzle in the subsection:

```latex
\subsection*{Notes and references}
```

Cite your sources by adding the following line in the `.tex` file:

```latex
\bibliography{\currfiledir/sources.bib}
```

## 5. **Compilation**

Go back to the parent root folder and edit `main.tex`, updating the line:

```latex
\input{enigmas/2026-01-02-freudenthal/text.tex}
```

so that it includes the correct version of your puzzle.

Use **Overleaf** (with LuaLaTeX) or run the following commands in your terminal:

```bash
lualatex main
bibtex main
lualatex main
lualatex main
```

This will generate your `main.pdf`. 

Zip your puzzle folder (no need to include the PDF) and send it by email to **contact.enigmath@proton.me**.