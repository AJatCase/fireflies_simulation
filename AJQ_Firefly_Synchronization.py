import numpy as np
import matplotlib.pyplot as plt

import argparse
import warnings

parser = argparse.ArgumentParser()
parser.add_argument("--distribution", type=str, default="poisson", help="Type of uncoupled time distribution.")
parser.add_argument("--mean_time_seconds", type=float, default=1.0, help="Mean time seconds.")
parser.add_argument("--variance_seconds_squared", type=float, default=float('nan'), help="Variance. Will throw an error if assigned for distribution with definite variance.")

args = parser.parse_args()
distribution = args.distribution
mean_time_seconds = args.mean_time_seconds
variance_seconds_squared = args.variance_seconds_squared

# SEEDED RANDOM
seed = 0x0402
rng = np.random.default_rng(seed=seed)
# lambda for generating next inter arrival interval

def make_poisson(mean_time_seconds, variance_seconds_squared):  # noqa: E302
    def next_time_rng(size):
        return rng.exponential(scale=1.0/mean_time_seconds, size=size)
    if not np.isnan(variance_seconds_squared):
        warnings.warn("Poisson forcefully overwrites user variance.")
    variance_seconds_squared = 1.0/(mean_time_seconds*mean_time_seconds)
    return next_time_rng, mean_time_seconds, variance_seconds_squared

if mean_time_seconds <= 0 or variance_seconds_squared <= 0:
    raise ValueError("Invalid numeric values passed.")

match distribution:
    case "poisson":
        next_time_rng, mean_time_seconds, variance_seconds_squared = make_poisson(mean_time_seconds, variance_seconds_squared)
    case _:
        raise ValueError("Unknown/unimplemented distribution type.")
        distribution = "poisson"
        make_poisson


print(f""""
    SIMULATION INFO:
        Distribution: {distribution}
        Mean Time (seconds): {mean_time_seconds}
        Variance (seconds^2): {variance_seconds_squared}
    """)

# ENVIRONMENT
start_time_seconds = 0.0
end_time_seconds = 60.0
number_fireflies = np.arange(2, 5, dtype=int)

# Responsiveness in seconds
reception_seconds = 1.0
delta = reception_seconds * mean_time_seconds
rate = 1.0/mean_time_seconds

times = []
for population_size in number_fireflies:
    # ballpark upfront allocation
    intervals = next_time_rng(size=(population_size,
                                    int(end_time_seconds/mean_time_seconds)))
    times = np.cumsum(intervals, axis=1)
    # need to order the times, and also get the index of the
    flat_times = times.ravel()
    ordered_times = np.sort(flat_times, axis=-1)
    flat_sort_indices = np.argsort(flat_times)
    row_indices, col_indices = np.unravel_index(flat_sort_indices, times.shape)
    ordered_matrix_indices = np.column_stack((row_indices, col_indices))

    for current_time_index in np.arange(np.size(flat_times),dtype=int):
        flat_times[current_time_index+1:]

plt.figure(figsize=(10, 5), dpi=100)

for i in range(4):
    # plt.vlines(x, ymin, ymax) draws a vertical line at each x coordinate
    plt.vlines(
        x=times[i],
        ymin=i + 0.6,
        ymax=i + 1.4,
        colors=f"C{i}",
        linewidth=1,
        label=f"Clock {i} (μ={mean_time_seconds}s)"
    )

# 4. Styling and Labels
plt.ylim(0.2, 4 + 0.8)
plt.yticks(range(1, 4 + 1), [f"Clock {i}" for i in range(4)])
plt.xlabel("Absolute Time (seconds)", fontsize=12)
plt.ylabel("Clock Population Indices", fontsize=12)
plt.title("Population Spike Trains (Poisson Point Processes)", fontsize=14, pad=15)
plt.grid(axis='x', linestyle='--', alpha=0.5)
plt.legend(loc='upper right', framealpha=0.9)
plt.tight_layout()

# 5. Display
plt.show()
