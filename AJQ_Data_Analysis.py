import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import glob
import os

#####
# DATA ANALYSIS ON RAW DATA FILES
# A csv represents one full experiment of a given epsilon and a given population.
#####

context_csv_files = glob.glob("raw_data/output_context_info*.csv")
raw_csv_files = glob.glob("raw_data/output_data*.csv")

dfs_context = {}
dfs_raw = {}
for file in context_csv_files:
    file_name = os.path.basename(file)
    dfs_context[file_name] = pd.read_csv(file)

for file in raw_csv_files:
    file_name = os.path.basename(file)
    dfs_raw[file_name] = pd.read_csv(file)


print("Extracted context files:", list(dfs_context.keys()), "\nTotal:", len(dfs_context))
print("Extracted data files:", list(dfs_raw.keys()), "\nTotal:", len(dfs_raw))

###
# TO DO:
# ANALYZE THE FREQUENCY AND AVERAGE CYCLE LENGTH OF SYNCHRONIZATIONS OF K OSCILLATORS
# ANALYZE THE LENGTH OF TOTAL SYNCHRONIZATIONS AFTER T=0
# ANALYZE THE POWER SPECTRUM/AUTOCORRELATION OF DATA
# ANALYZE THE FREQUENCY OF RENEWAL COMPARED TO THE DELTA PARAMETER/POPULATION SIZE
# AUTHENTICATE THE GEOMETRIC SERIES AND EULER THEOREM RESULT FOR THE PROBABILITY AT LARGE POPULATION
###

