# Spark vs Hadoop MapReduce for Association Mining

CS-895 Big Data Analytics semester project.

We compare Apache Spark and Hadoop MapReduce on the same association-rule mining task, and test whether job settings can predict runtime.

## Data

- **Main dataset:** UMass Smart* 2017 release, Home A. Download `HomeA-electrical.tar.gz` and `HomeA-weather.tar.gz` from https://traces.cs.umass.edu/docs/traces/smartstar/
- **Second dataset:** Higgs Boson, UCI repository (planned; see Limitations).

## Environment

- Google Colab (CPU runtime)
- Python 3.13, PySpark 4.0.4, Java 17
- Hadoop 3.3.6 in local (single-node) mode

## Steps

1. **Prepare transactions** (`TEST_DATA.ipynb`): extract the Home A archives. Sum the 30-minute appliance readings from `HomeA-meter2_2014.csv` to hourly, join to the hourly weather from `homeA2014.csv`, cluster the 11 appliances into 4 usage patterns with K-means, bin the weather into Yang & Wu's markers, and save `transactions_homeA_2014.csv` (8,754 rows, 7 items each).
2. **Spark run:** FP-Growth with minimum support 0.1 and confidence 0.9.
3. **Hadoop run:** two Hadoop Streaming passes. Pass 1 (`mapper1.py`, `reducer1.py`) counts all itemsets; the counts are filtered at the support threshold. Pass 2 (`rules.py`) forms rules at confidence 0.9.
4. **Sweep:** rows (2,000, 5,000, 8,754) by support (0.05, 0.1, 0.2), three repeats each, both engines. Results go to `results/sweep_log.csv`.
5. **Rule check:** Hadoop's multi-item-consequent rules are separated from the single-consequent rules that Spark's FP-Growth produces. Outputs are in `results/rules_*.txt`.

## Results

- Frequent itemset counts match between Spark and Hadoop in every setting.
- At 8,754 rows and support 0.1, both engines return 132 itemsets and 17 single-consequent rules.
- Spark is about 15 to 30 times faster than Hadoop in this single-node setup (see `results/sweep_log.csv`).

## Limitations

- Single node, local mode: the timings show framework overhead on one machine, not distributed scaling.
- One home, one year of data.
- Spark uses FP-Growth; Hadoop uses exhaustive subset enumeration, which is practical only for short transactions (7 items here).
- Hadoop returns multi-item-consequent rules that Spark does not.
- Peak memory is not yet recorded for every run.

## Results files

- `results/sweep_log.csv`: timing and counts for every run in the sweep.
- `results/run_log.csv`: the first timing runs.
- `results/rules_005.txt`, `rules_01.txt`, `rules_02.txt`: Hadoop rule outputs at 2,000 rows for supports 0.05, 0.1, 0.2.
