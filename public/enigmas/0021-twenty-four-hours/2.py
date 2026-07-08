if __name__ == "__main__":
    sol = []
    S = []
    P = []
    C = []
    V = []
    for e in range(5, 9):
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

    t = 0
    while True:
        t += 1
        if len(sol) == 1:
            break
        S, P, C, V, sol = eliminate(S, P, C, V, sol)
    print(t, sol)
 