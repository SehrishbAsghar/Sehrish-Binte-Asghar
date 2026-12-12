import csv, time, os
import pandas as pd
from pyspark.sql import SparkSession
from pyspark.ml.fpm import FPGrowth

spark = (SparkSession.builder.appName("homeA_arm")
         .master("local[*]").config("spark.driver.memory", "4g").getOrCreate())

# Read the baskets; keep only the items, not the timestamp
rows = []
with open("transactions_homeA_2014.csv") as f:
    for ts, items in csv.reader(f):
        rows.append(items.split(","))
df = spark.createDataFrame([(r,) for r in rows], ["items"])

MIN_SUP, MIN_CONF = 0.1, 0.9
t0 = time.time()
model = FPGrowth(itemsCol="items", minSupport=MIN_SUP, minConfidence=MIN_CONF).fit(df)
n_itemsets = model.freqItemsets.count()   # count() forces the work, so it is timed
n_rules = model.associationRules.count()
seconds = time.time() - t0
print(f"itemsets: {n_itemsets}, rules: {n_rules}, time: {seconds:.2f} s")
