import numpy as np

def unique_value_indices(lst):
    counts = {}
    for x in lst:
        counts[x] = counts.get(x, 0) + 1
    return [idx for idx, val in enumerate(lst) if counts[val] == 1]

def eliminate(S, P, C, V, sol):
    n = len(S)
    iS = unique_value_indices(S)
    iP = unique_value_indices(P)
    iC = unique_value_indices(C)
    iV = unique_value_indices(V)
    indices = [i for i in range(n) if not i in iS+iP+iC+iV]
    return S[indices], P[indices], C[indices], V[indices], sol[indices]

if __name__ == "__main__":
    sol = []
    S = []
    P = []
    C = []
    V = []
    for e in range(5, 11):
        for d in range(1,e):
            for c in range(1,d):
                for b in range(1,c):
                    for a in range(1,b):
                        S.append(a+b+c+d+e)
                        P.append(a*b*c*d*e)
                        C.append(a**2+b**2+c**2+d**2+e**2)
                        V.append((a+b+c)*(d+e))
                        sol.append([a,b,c,d,e])
    sol = np.array(sol)
    S = np.array(S)
    P = np.array(P)
    C = np.array(C)
    V = np.array(V)

    for t in range(24):
        print(len(sol))
        if len(sol) == 1:
            break
        S, P, C, V, sol = eliminate(S, P, C, V, sol)
    print(sol)
 