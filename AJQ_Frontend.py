import argparse
import warnings
import numpy as np
import AJQ_Firefly_Synchronization as process

parser = argparse.ArgumentParser()
parser.add_argument("--distribution", type=str, default="poisson", help="Type of uncoupled time distribution.")
parser.add_argument("--mean_time_seconds", type=float, default=1.0, help="Mean time seconds.")
parser.add_argument("--variance_seconds_squared", type=float, default=float('nan'), help="Variance. Will throw an error if assigned for distribution with definite variance.")
parser.add_argument("--seed", type=int, default=0x3540, help="Seed of random number generator.")
parser.add_argument("--populations", type=int, nargs='+', default=(2), help="List of population sizes to generate for.")
parser.add_argument("--max_samples", type=int, default=80, help="Maximum samples to be generated (not the final count of samples displayed!)")
parser.add_argument("--delta", type=float, nargs='+', default=[1.0], help="Delta (seconds) if default. Alpha (seconds-#clocks) if --scale-pop is passed.")
parser.add_argument("--scale_pop", action='store_true', help="Pass this flag to scale the contributions of individual oscillators.")
parser.add_argument("--no_display", action='store_true', help="Pass this flag to run the uninterrupted loop with stored output.")
parser.add_argument("--save_data", action='store_true', help="Pass this flag to save raw data files.")
parser.add_argument("--experiments", type=int, default=1, help="Number of experiments to run this test for.")

args = parser.parse_args()
distribution = args.distribution
mean_time_seconds = args.mean_time_seconds
variance_seconds_squared = args.variance_seconds_squared
populations = np.array(args.populations)
max_samples = args.max_samples
delta = np.array(args.delta)
scale_pop = args.scale_pop
no_display = args.no_display
save_data = args.save_data
experiments = args.experiments

# SEEDED RANDOM
seed = args.seed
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
        next_time_rng, mean_time_seconds, variance_seconds_squared \
            = make_poisson(mean_time_seconds, variance_seconds_squared)
    case _:
        raise ValueError("Unknown/unimplemented distribution type.")
        distribution = "poisson"
        make_poisson(mean_time_seconds, variance_seconds_squared)

process.run_with_parameters(mean_time_seconds, distribution,
                            variance_seconds_squared, next_time_rng, rng, seed,
                            populations, max_samples, delta, scale_pop, no_display,
                            save_data, experiments)
