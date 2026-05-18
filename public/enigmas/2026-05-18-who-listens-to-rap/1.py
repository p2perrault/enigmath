from itertools import permutations

NATIONALITIES = ["French", "English", "Italian", "Spanish"]
COLOURS       = ["Red", "White", "Yellow", "Blue"]
DRINKS        = ["Water", "Beer", "Coffee", "Wine"]
MUSIC         = ["Classical", "Rock", "Jazz", "Rap"]

def adjacent(p, q):
    return abs(p - q) == 1

def solve():
    k = 0
    solutions = []

    for col in permutations(COLOURS):
        # Prune C1
        k += 1
        if col[1] != "White":
            continue
        
        for mus in permutations(MUSIC):
            # Prune C4
            k += 1
            if not adjacent(mus.index("Rock"), col.index("Yellow")):
                continue
            # Prune C2
            k += 1
            if mus.index("Classical") != col.index("Red"):
                continue
        
            for drk in permutations(DRINKS):
                # Prune C7
                k += 1
                if col.index("Yellow") != drk.index("Coffee"):
                    continue
                # Prune C6
                k += 1
                if not adjacent(mus.index("Jazz"), drk.index("Water")):
                    continue
                # Prune C10
                k += 1
                if mus.index("Rock") != drk.index("Wine"):
                    continue

                for nat in permutations(NATIONALITIES):
                    # Prune C3
                    k += 1
                    if not adjacent(nat.index("French"), drk.index("Beer")):
                        continue
                    # Prune C5
                    k += 1
                    if not adjacent(nat.index("Italian"), col.index("White")):
                        continue
                    # Prune C8
                    k += 1
                    if not adjacent(mus.index("Classical"), nat.index("Spanish")):
                        continue
                    # Prune C9
                    k += 1
                    if not adjacent(nat.index("Italian"), drk.index("Coffee")):
                        continue

                    solutions.append((nat, col, drk, mus))
    return solutions, k

def display(nat, col, drk, mus):
    W = 14
    headers = ["Nationality", "Colour", "Drink", "Music"]
    rows    = [nat, col, drk, mus]
    sep     = "+" + ("-" * W + "+") * 5

    print(sep)
    print(f"| {'House':^{W-1}}", end="")
    for h in headers:
        print(f"| {h:^{W-1}}", end="")
    print("|")
    print(sep)

    for i in range(4):
        print(f"| {'House ' + str(i + 1):^{W-1}}", end="")
        for row in rows:
            print(f"| {row[i]:^{W-1}}", end="")
        print("|")

    print(sep)

if __name__ == "__main__":
    solutions, n_visit = solve()
    print(f'{n_visit} tests done.')
    if not solutions:
        print("No solution found.")
    else:
        print(f"{len(solutions)} solution(s) found:\n")
        for nat, col, drk, mus in solutions:
            display(nat, col, drk, mus)