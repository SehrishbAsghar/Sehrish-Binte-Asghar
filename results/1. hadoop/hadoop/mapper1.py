import sys, itertools
for line in sys.stdin:
    ts, items = line.rstrip("\n").split(",", 1)
    items = sorted(items.strip('"').split(","))
    for k in range(1, len(items) + 1):
        for combo in itertools.combinations(items, k):
            print(",".join(combo) + "\t1")
