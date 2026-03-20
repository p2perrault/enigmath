def augment_1(IP):
    out = []
    for a in IP:
        out.append(IP + [a + 1.])
    return out

def augment_2(IP):
    out = []
    for a in IP:
        for b in IP:
            if 0 <= b - a <= 1:
                out.append(IP + [(1 + a + b) / 2])
    return out

def gen_IPs(previous_IP):
    IPs = []
    for IP in previous_IP:
        IPs += augment_1(IP) + augment_2(IP)
    return IPs

def show(n, IPs):
    DPs = [[x - y for x in IP for y in IP if x >= y] for IP in IPs]
    print(f'durées que l’on peut mesurer à l’aide de {n} cordes: ', sorted(set(sum(DPs, []))))

for n in range(5):
    if n == 0:
        IPs = [[0]]
    else:
        IPs = gen_IPs(IPs)
    show(n, IPs)
