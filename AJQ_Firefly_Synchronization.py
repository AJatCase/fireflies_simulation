import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

def run_with_parameters(mean_time_seconds, distribution,
                        variance_seconds_squared, next_time_rng, rng, seed,
                        populations, max_samples, deltas, scale_pop,
                        no_display, save_data, experiments):
    print(f""""
        SIMULATION INFO:
            Distribution: {distribution}
            Mean Time (seconds): {mean_time_seconds}
            Variance (seconds^2): {variance_seconds_squared}
            Seed: {seed}
            Max Samples: {max_samples}
            Deltas: {deltas}
            Scaled: {scale_pop}
        """)

    # ENVIRONMENT
    number_fireflies = populations  # np.arange(2, 5, dtype=int)
    noise_samples = max_samples
    num_graphs = np.size(deltas)

    times = []

    for m in np.arange(experiments):
        for population_size in number_fireflies:
            # extra subplot for unsynced version
            #fig, ax = plt.subplots(
            #    num_graphs + 1, 1, figsize=(10, 4 * num_graphs), dpi=100)
            if scale_pop:
                delta_list = deltas/population_size
            else:
                delta_list = deltas

            # upfront random event train generation
            intervals = next_time_rng(size=(population_size,
                                            noise_samples))
            # used to index into different elements
            population_id_range = np.arange(population_size, dtype=int)

            times = np.cumsum(intervals, axis=1)  # sum up along the noise samples

            times_unsynced = times.copy()  # for the unsynced sample we truncate at the smallest last time
            times_unsynced_trunc = np.where(
                times_unsynced < np.min(times_unsynced[:, -1]),
                times_unsynced, np.nan)

            # FIRST PLOT THE UNSYNCED SAMPLE
            #for k in range(population_size):
                #ax[0].vlines(
                #    x=times_unsynced_trunc[k],
                #    ymin=k + 0.6,
                #    ymax=k + 1.4,
                #    colors="k",
                #    linewidth=1
                #)
            #ax[0].set_ylim(0.2, population_size + 0.8)
            #ax[0].set_title(rf"Unsynchronized Clocks $(\delta=0)$", fontsize=14, pad=1)
            #ax[0].grid(axis='x', linestyle='--', alpha=0.5)

            for i in np.arange(0, num_graphs):
                times = times_unsynced
                epsilon = delta_list[i]
                indicies = np.zeros(population_size, dtype=int)  # indicies for each vector
                #
                # Method independently counts up each poisson clock, performing evaluations in order of the next interval
                #
                while np.all(indicies < noise_samples):  # count until one of the indicies reaches the end
                    #print(indicies)
                    previous_times = times[
                        population_id_range,
                        np.maximum(indicies-1, 0)]  # //ss
                    current_times = times[population_id_range, indicies]
                    current_time = np.min(current_times)
                    current_time_index = np.argmin(current_times)  # firefly number with soonest event
                    #print(f"""Current candidates: {current_times},
                    #    Next soonest time: {current_time},
                    #    Next soonest time index: {current_time_index}""")

                    # only perform offset once you've checked that the 'last instant' for each time is not this instant
                    temporal_offset = np.where(
                        np.logical_or(
                            previous_times < current_time, indicies == 0
                            ),
                        np.minimum(epsilon, current_times - current_time),
                        0)  # we expect that this will have no effect on simultaneous fireflies

                    #print(f"temporal_offset: {temporal_offset}")
                    #fully offset all values to the left of the indicies by this value
                    for j in population_id_range:
                        times[j, indicies[j]:] = \
                            times[j, indicies[j]:] - temporal_offset[j]

                    indicies[current_time_index] += 1  # count up for firefly
                    # input("...")

                # truncate the array to parsed index of smallest value
                minimum_value = np.min(current_times)
                #print(minimum_value)
                times_synced_trunc = np.where(times < minimum_value, times, np.nan)

                #a = ax[i+1]
                #for k in range(population_size):
                #    # plt.vlines(x, ymin, ymax) draws a vertical line at each x coordinate
                #    a.vlines(
                #        x=times_synced_trunc[k],
                #        ymin=k + 0.6,
                #        ymax=k + 1.4,
                #        colors="k",
                #        linewidth=1
                #    )
                #a.set_ylim(0.2, population_size + 0.8)
                #a.set_ylabel("Clock #")
                #a.set_xlabel("Time (seconds)", fontsize=12)
                #a.set_title(rf"Coupled Clocks $(\epsilon={epsilon:.2f})$", fontsize=14, pad=1)
                #a.grid(axis='x', linestyle='--', alpha=0.5)

                #fig.tight_layout()

                if save_data:
                    output_dir = Path("./raw_data")
                    output_dir.mkdir(parents=True, exist_ok=True)
                    output_file_name = f"output_data{population_size}_e{epsilon:.2f}_{m}.csv"
                    data = {
                        'distribution': distribution,
                        'mean_time_seconds': mean_time_seconds,
                        'variance_seconds_squared': variance_seconds_squared,
                        'seed': seed,
                        'max_samples': max_samples,
                        'epsilon': epsilon,
                        'scaled': scale_pop,
                        'population_size': population_size,
                        'experiments': experiments,
                        'data': output_file_name
                    }
                    info_frame = pd.DataFrame([data])
                    info_frame.to_csv(output_dir / f"output_context_info{population_size}_e{epsilon:.2f}_{m}.csv")
                    time = times_synced_trunc.reshape(-1, times_synced_trunc.shape[-1])
                    clock, arrival = np.indices(times_synced_trunc.shape)
                    raw_frame = pd.DataFrame(np.column_stack((clock.ravel(), arrival.ravel(), time.ravel())), columns = ["clock", "arrival", "time"])
                    raw_frame.to_csv(output_dir / output_file_name)

            #fig.savefig(f"output_graphs_p{population_size}_{m}.pdf",
            #            bbox_inches="tight")
            if not no_display:
                plt.show()
