import math, numpy as np

def compatible_sums(M, p):
    out = []
    for u in range(2, int(math.isqrt(p)) + 1):
        if p % u == 0:
            v = p // u
            s = u + v 
            if v >= 2 and u != v and s <= M:
                out.append(s)
    return list(set(out))

def compatible_products(M, s):
    if s > M:
        return []
    out = []
    for u in range(2,int(s/2) + 1):
        if u != s - u:
            out.append(u * (s - u))
    return list(set(out))

def is_in_P1(M, p):
    if len(compatible_sums(M, p)) < 2:
        return False
    return True

def is_in_S2(M, s):
    for p in compatible_products(M, s):
        if not is_in_P1(M, p):
            return False
    return True

def proof_stable(M, sol):
    s_star = np.sum(sol)
    p_star = np.prod(sol)
    assert is_in_S2(M, s_star)

    sums_in_S2 = [s_star]
    prods_not_in_P3 = []
    for p in compatible_products(np.inf, s_star):
        if p == p_star:
            assert len([s for s in compatible_sums(np.inf, p) if s!= s_star and is_in_S2(np.inf, s)]) == 0
            continue
        in_S2 = [s for s in compatible_sums(M, p) if s!= s_star and is_in_S2(M, s)]
        assert len(in_S2) > 0
        sums_in_S2.append(in_S2[0])
        prods_not_in_P3.append(p)

    print(f"{np.array(sorted(set(sums_in_S2)))} are in S_2({M}), and therefore in S_2(M) for all M >= {M}.")
    print(f"P3(M) therefore does not contain {np.array(sorted(set(prods_not_in_P3)))}, but does contain {p_star}.")
    print(f"Therefore, exactly one of the products compatible with {s_star} is in P3(M) (namely {p_star}), so {s_star} is in S4(M).")

if __name__ == "__main__":
    proof_stable(1685, (4,61))