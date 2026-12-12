import math, time, subprocess, os, csv
import numpy as np, pandas as pd
from pyspark.ml.fpm import FPGrowth

STREAM = "/content/hadoop-3.3.6/share/hadoop/tools/lib/hadoop-streaming-3.3.6.jar"
CONF, REPS = 0.9, 3
ROWS, SUPPORTS = [2000, 5000, 8754], [0.05, 0.1, 0.2]
LOG = "sweep_log.csv"

def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)

lines = open("transactions_homeA_2014.csv").read().splitlines()
N_ALL = len(lines)
rng = np.random.default_rng(0)

# Fixed row subsets, staged once
subsets = {}
for n in ROWS:
    idx = sorted(rng.choice(N_ALL, n, replace=False)) if n < N_ALL else list(range(N_ALL))
    subsets[n] = idx
    with open(f"input_{n}.csv", "w") as f:
        f.write("\n".join(lines[i] for i in idx) + "\n")
    run(f"hadoop fs -rm -r -f /in_{n} 2>/dev/null; hadoop fs -mkdir -p /in_{n}; "
        f"hadoop fs -put -f input_{n}.csv /in_{n}/")

def spark_run(n, sup):
    rows_ = [lines[i].split(",", 1)[1].strip('"').split(",") for i in subsets[n]]
    df = spark.createDataFrame([(r,) for r in rows_], ["items"])
    t0 = time.time()
    model = FPGrowth(itemsCol="items", minSupport=sup, minConfidence=CONF).fit(df)
    n_items = model.freqItemsets.count()
    n_rules = model.associationRules.count()
    return n_items, n_rules, time.time() - t0

def hadoop_run(n, sup, rep):
    tag = f"{n}_{str(sup).replace('.', '')}_{rep}"
    min_count = math.ceil(sup * n)
    t0 = time.time()
    run(f"hadoop jar {STREAM} -input /in_{n} -output /o1_{tag} "
        f"-mapper 'python3 mapper1.py' -reducer 'python3 reducer1.py' "
        f"-file mapper1.py -file reducer1.py 2>/dev/null")
    run(f"hadoop fs -cat /o1_{tag}/part-* | awk -F'\\t' '$2 >= {min_count}' | sort > freq.txt")
    run(f"hadoop fs -rm -r -f /in4_{tag} 2>/dev/null; hadoop fs -mkdir -p /in4_{tag}; "
        f"hadoop fs -put -f freq.txt /in4_{tag}/")
    run(f"hadoop jar {STREAM} -input /in4_{tag} -output /o2_{tag} "
        f"-mapper 'python3 rules.py' -file rules.py -file freq.txt 2>/dev/null")
    n_items = int(run("wc -l < freq.txt").stdout.strip())
    n_rules = int(run(f"hadoop fs -cat /o2_{tag}/part-* | wc -l").stdout.strip())
    return n_items, n_rules, time.time() - t0

# Resume: skip runs already in the log
done = set()
if os.path.exists(LOG):
    prev = pd.read_csv(LOG)
    done = set(zip(prev.engine, prev.rows, prev.min_support, prev.run))

for n in ROWS:
    for sup in SUPPORTS:
        for rep in range(1, REPS + 1):
            for engine in ("spark", "hadoop"):
                if (engine, n, sup, rep) in done:
                    continue
                if engine == "spark":
                    n_items, n_rules, secs = spark_run(n, sup)
                else:
                    n_items, n_rules, secs = hadoop_run(n, sup, rep)
                rec = {"engine": engine, "rows": n, "min_support": sup, "run": rep,
                       "min_conf": CONF, "itemsets": n_items, "rules": n_rules,
                       "seconds": round(secs, 2)}
                pd.DataFrame([rec]).to_csv(LOG, mode="a", header=not os.path.exists(LOG), index=False)
                print(rec)
