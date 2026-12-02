# FIREFLIES SIMULATION PROJECT

This is the code repository for numerical implementation of stochastic coupled impulse oscillators (fireflies).
For more details on implementation and results, including an AI discosure, see report.

# INSTALL

- Clone repository.
- Set up environment in root of repository (dependencies should be loaded from `requirements.txt`).

# RUN

- Use `python3 AJQ_Frontend.py --help` to see options.
- Example: `python3 AJQ_Frontend.py --populations 2 7 10 --scale_pop --delta 0.1 0.5 1.0`
 This generates 3 figures, showing how populations of 2, 7, and 10 interact over the alpha-values 0.1, 0.5, 1.0.

 `AJQ_Frontend.py` allows you to run experiments from the command line.
 `AJQ_Firefly_Synchronization.py` has the implementation details of the simulation.
 `AJQ_Data_Analysis.py` uses the available stored data in the `raw_data` directory to produce useful analysis; the more data over the whole parameter space, the better.
