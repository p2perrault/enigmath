def one_step_transpositions(perm):
    n = len(perm)
    results = set()

    for i in range(n):
        for j in range(i+1, n+1):
            block = perm[i:j]
            rest = perm[:i] + perm[j:]
            for k in range(len(rest)+1):
                if k == i:
                    continue
                new_perm = rest[:k] + block + rest[k:]
                results.add(tuple(new_perm))
    return results

def count_alternating_cycles(perm):
    n = len(perm)
    pi = [0] + list(perm) + [n+1]
    remaining_edges = {}
    for i in range(1, n+2):
        remaining_edges[('red', i-1)] = i
        remaining_edges[('blue', pi[i])] = pi[i-1]
    cycles = 0
    while len(remaining_edges) > 0:
        (label, _), tip = remaining_edges.popitem()
        while not tip is None:
            label = 'red' if label=='blue' else 'blue'
            tip = remaining_edges.pop((label, tip), None)
        cycles += 1

    return cycles

if __name__ == "__main__":
    perm = [13,12,11,10,9,8,7,6,5,4,3,2,1]
    print(set([count_alternating_cycles(p) for p in one_step_transpositions(perm)]))
