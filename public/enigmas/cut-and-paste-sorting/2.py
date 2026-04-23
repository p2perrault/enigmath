if __name__ == "__main__":
    perm = [12,11,10,9,8,7,6,5,4,3,2,1]
    print(count_alternating_cycles(perm))
    print(set([count_alternating_cycles(p) for p in one_step_transpositions(perm)]))
    print(set([count_alternating_cycles(p_) for p in one_step_transpositions(perm) for p_ in one_step_transpositions(p)]))