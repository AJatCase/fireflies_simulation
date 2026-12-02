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
seed = 0x3540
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
end_time_seconds = 80.0
number_fireflies = [2]  # np.arange(2, 5, dtype=int)

# Responsiveness in seconds
reception_seconds = 0.15
delta = reception_seconds
rate = 1.0/mean_time_seconds

times = []
for population_size in number_fireflies:
    # ballpark upfront allocation
    noise_samples = int(end_time_seconds/mean_time_seconds)
    intervals = next_time_rng(size=(population_size,
                                    noise_samples))
    times = np.cumsum(intervals, axis=1)
    times_unsynced = times.copy()

    indicies = np.zeros(population_size, dtype=int)  # indicies for each vector
    #
    # Method independently counts up each poisson clock, performing evaluations in order of the next interval
    #
    population_id_range = np.arange(population_size, dtype=int)
    while np.all(indicies < noise_samples):  # count until one of the indicies reaches the end
        print(indicies)
        previous_times = times[population_id_range, np.maximum(indicies-1,0)] #//ss
        current_times = times[population_id_range, indicies]
        current_time = np.min(current_times)
        current_time_index = np.argmin(current_times)  # firefly number with soonest event
        print(f"""Current candidates: {current_times},
            Next soonest time: {current_time},
            Next soonest time index: {current_time_index}""")

        # only perform offset once you've checked that the 'last instant' for each time is not this instant
        temporal_offset = np.where(
            np.logical_or(previous_times < current_time, indicies == 0),
            np.minimum(delta, current_times - current_time),
            0)  # we expect that this will have no effect on simultaneous fireflies

        print(f"temporal_offset: {temporal_offset}")
        #fully offset all values to the left of the indicies by this value
        for i in population_id_range:
            times[i, indicies[i]:] = \
                times[i, indicies[i]:] - temporal_offset[i]

        indicies[current_time_index] += 1  # count up for firefly
        # input("...")

    # truncate the array to parsed index of smallest value
    minimum_value = np.min(current_times)
    print(minimum_value)
    times_synced_trunc = np.where(times < minimum_value, times, np.nan)
    times_unsynced_trunc = np.where(
        times_unsynced < np.min(times_unsynced[population_id_range, indicies-1]), times_unsynced, np.nan)

#plt.figure(figsize=(10, 5), dpi=100)

#SHOW SYNCED & UNSYNCED
#plt.figure(figsize=(10,5), dpi=100)
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 10), dpi=100)

for i in range(number_fireflies[-1]):
    ax1.vlines(
        x=times_unsynced_trunc[i],
        ymin=i + 0.6,
        ymax=i + 1.4,
        colors="k",
        linewidth=1
    )
ax1.set_ylim(0.2, number_fireflies[-1] + 0.8)
ax1.set_title("Unsynchronized Spike Trains", fontsize=14, pad=1)
ax1.grid(axis='x', linestyle='--', alpha=0.5)
ax1.legend(loc='upper right', framealpha=0.9)

for i in range(number_fireflies[-1]):
    # plt.vlines(x, ymin, ymax) draws a vertical line at each x coordinate
    ax2.vlines(
        x=times_synced_trunc[i],
        ymin=i + 0.6,
        ymax=i + 1.4,
        colors="k",
        linewidth=1
    )
ax2.set_ylim(0.2, number_fireflies[-1] + 0.8)
ax2.set_ylabel("Clock #")
ax2.set_xlabel("Time (seconds)", fontsize=12)
ax2.set_title("Coupled Spike Trains", fontsize=14, pad=1)
ax2.grid(axis='x', linestyle='--', alpha=0.5)
ax2.legend(loc='upper right', framealpha=0.9)


fig.tight_layout()

fig.savefig("test_run.svg", bbox_inches="tight")
plt.show()
