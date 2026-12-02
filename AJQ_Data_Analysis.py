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


#print("Extracted context files:", list(dfs_context.keys()), "\nTotal:", len(dfs_context))
#print("Extracted data files:", list(dfs_raw.keys()), "\nTotal:", len(dfs_raw))

###
# TO DO:
# ANALYZE THE FREQUENCY AND AVERAGE CYCLE LENGTH OF SYNCHRONIZATIONS OF K OSCILLATORS
# ANALYZE THE LENGTH OF TOTAL SYNCHRONIZATIONS AFTER T=0
# ANALYZE THE POWER SPECTRUM/AUTOCORRELATION OF DATA
# ANALYZE THE FREQUENCY OF RENEWAL COMPARED TO THE DELTA PARAMETER/POPULATION SIZE
# AUTHENTICATE THE GEOMETRIC SERIES AND EULER THEOREM RESULT FOR THE PROBABILITY AT LARGE POPULATION
###

def probability(epsilon, lmbda, n):
    k = np.arange(1, n)[:, np.newaxis]
    exponent = epsilon * k * (n - k) * lmbda
    product_terms = 1.0 - np.exp(-exponent)
    return np.prod(product_terms, axis=0)

def probability_sum(epsilon, lmbda, n):
    k = np.arange(-n, n+1)
    signs = (-1.0) ** k
    k_terms = k * (3 * k - 1) / 2

    # Use np.newaxis to broadcast x across the k dimensions.
    # This creates a grid of shape (..., len(k))
    exponent = epsilon[:, np.newaxis] * k_terms/n

    # Evaluate the terms inside the summation
    sum_terms = signs * np.exp(-exponent * lmbda)

    # Sum over the k axis (the last axis) and square the result
    return 1.0 - np.sum(sum_terms, axis=-1) ** 2

epsilons = []
for filename, df in dfs_context.items():
    epsilons.extend(df['epsilon'])

all_epsilons = np.sort(epsilons)

lower_bound = np.min(all_epsilons)
upper_bound = np.max(all_epsilons)
h = 0.0001
xrange = np.arange(lower_bound, upper_bound, h)
mean_time_seconds = list(dfs_context.values())[0].mean_time_seconds[0]
#print(mean_time_seconds)
Pstarhuh = probability(xrange, 3.0/mean_time_seconds, list(dfs_context.values())[0].population_size[0])
Pstar1 = probability(xrange, 1.0/mean_time_seconds, list(dfs_context.values())[0].population_size[0])
Pstar2 = probability_sum(xrange, 1.0/mean_time_seconds, list(dfs_context.values())[0].population_size[0])

# Empirical Counting
# either a full cascade happened, or it didn't

successes = np.zeros(np.size(all_epsilons))

for filename, df in dfs_context.items():
    ep = df['epsilon'][0]  # get the epsilon for this experiment
    s = df.loc[0, 'data']
    #print(s)
    dr = dfs_raw[s]  # get the data for this experiment
    df_initials = dr[dr['arrival'] == 0.0]['time'] \
        .to_numpy().copy()  # get the first arrivals for this experiment
    #print(filename, " ", df_initials)

    tol = 0.0001 # necessary for float comparison
    if np.all(np.abs(df_initials[0] - df_initials) < tol):
        successes[np.where(ep == all_epsilons)] += 1  # count as a successful resync
experiments = list(dfs_context.values())[0].experiments[0]
Pstart_emp = successes / experiments # experiments


plt.figure(figsize=(10,12), dpi=100)
plt.plot(xrange, Pstar1, label=rf"Prediction (Nested Product Probability $\lambda$)")
plt.plot(xrange, Pstar2, label="Predicted (Pentagonal Number Theorem)")
plt.plot(xrange, Pstarhuh, label=rf"Adjusted Prediction ($3\lambda$)")
plt.plot(all_epsilons, Pstart_emp, label=f"Simulated (Experiments={experiments})")
plt.title("Probability of a Full Cascade at t=0", fontsize=24)
plt.ylabel("Probability", fontsize=24)
plt.xlabel("Epsilon", fontsize=24)
plt.legend(loc='best', fontsize=12, frameon=True)

plt.savefig("analysis.pdf")
plt.show()
