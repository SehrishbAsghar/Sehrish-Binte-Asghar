import sys, itertools
# Reads freq.txt (pass 1 output) and builds rules with confidence >= 0.9
counts = {}
for line in open("freq.txt"):
    key, cnt = line.rstrip("\n").split("\t")
    counts[frozenset(key.split(","))] = int(cnt)
MIN_CONF = 0.9
for line in sys.stdin:
    key, cnt = line.rstrip("\n").split("\t")
    items = key.split(",")
    if len(items) < 2: continue
    full = frozenset(items)
    for k in range(1, len(items)):
        for ant in itertools.combinations(items, k):
            a = frozenset(ant)
            conf = counts[full] / counts[a]
            if conf >= MIN_CONF:
                cons = ",".join(sorted(full - a))
                print(f"{','.join(sorted(a))} -> {cons}\t{conf:.4f}")
