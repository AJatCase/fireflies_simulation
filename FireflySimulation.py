#!/usr/bin/env python
# coding: utf-8

# In[64]:





# In[ ]:





# In[ ]:





# In[85]:





# In[86]:





# In[89]:


import numpy as np

def impact(x):
    Y_max = 0.8
    k = 10.0
    phi_c = 0.0
    y_0 = 1.0

    phi = (x + 0.5) % 1 - 0.5

    alpha = 2 / (
        np.tanh(k * (0.5 - phi_c)) +
        np.tanh(k * (0.5 + phi_c))
    )

    u = alpha * (y_0 - np.tanh(k * (phi - phi_c)))

    wrapped = u - 2 * np.floor((u + 1) / 2)

    return -Y_max * wrapped * np.abs(phi)



class Firefly:
    def __init__(self, period):
        self.period = period
        self.next_flash = period
        self.time_of_previous_flash = 0.0

    def flash(self, time):
        alpha = 0.1
    
        observed_period = time - self.time_of_previous_flash
    
        self.period = (1 - alpha) * self.period + alpha * observed_period
    
        self.next_flash = time + self.period
        self.time_of_previous_flash = time
    
    def respond(self, time):
        phase = (time - self.time_of_previous_flash) / (
            self.next_flash - self.time_of_previous_flash
        )
    
        phase = max(0, min(1, phase))
    
        Responsiveness = 10
    
        self.next_flash += Responsiveness * self.period * impact(phase)


firefly1 = Firefly(period=1.0)
firefly2 = Firefly(period=1.2)

fireflies = [firefly1, firefly2]

time = 0.0
max_time = 200.0

flash_history = [[], []]



period1_history = []
period2_history = []
time_history = []

while time <= max_time:


    # Identify all fireflies ready to flash
    flashing = [
        i for i, f in enumerate(fireflies)
        if time >= f.next_flash
    ]

    # Reset fireflies that are flashing
    for i in flashing:
        fireflies[i].flash(time)
        flash_history[i].append(time)

    # Apply the impact to fireflies that did not flash
    for i in flashing:
        for j in range(len(fireflies)):
            if j not in flashing:
                fireflies[j].respond(time)

    period1_history.append(firefly1.period)
    period2_history.append(firefly2.period)
    time_history.append(time)

    # Increase time
    time = min(f.next_flash for f in fireflies)

import matplotlib.pyplot as plt

plt.figure(figsize=(10, 5))

plt.plot(time_history, period1_history, label="Firefly 1")
plt.plot(time_history, period2_history, label="Firefly 2")

plt.xlabel("Time")
plt.ylabel("Period")
plt.title("Firefly Periods Over Time")
plt.legend()
plt.grid()
plt.show()


# In[ ]:





# In[ ]:





# In[37]:





# In[59]:


import numpy as np
import matplotlib.pyplot as plt

phases = np.linspace(0, 1, 1000)
impacts = [impact(p) for p in phases]

plt.plot(phases, impacts)
plt.axhline(0, color="black", linestyle="--")
plt.xlabel("Phase")
plt.ylabel("Impact")
plt.title("Firefly Phase Response Curve")
plt.grid()
plt.show()


# In[114]:


import numpy as np
import matplotlib.pyplot as plt

# Global parameters
num_fireflies = 10
vision_distance = 10
max_time = 200.0
Responsiveness = 2.5


def impact(x):
    Y_max = 0.8
    k = 10.0
    phi_c = 0.0
    y_0 = 1.0

    phi = (x + 0.5) % 1 - 0.5

    alpha = 2 / (
        np.tanh(k * (0.5 - phi_c)) +
        np.tanh(k * (0.5 + phi_c))
    )

    u = alpha * (y_0 - np.tanh(k * (phi - phi_c)))

    wrapped = u - 2 * np.floor((u + 1) / 2)

    return -Y_max * wrapped * np.abs(phi)


class Firefly:
    def __init__(self, period):
        self.period = period
        self.next_flash = period
        self.time_of_previous_flash = 0.0

        # Random location in a 1 by 1 square
        self.x = np.random.uniform(0, 1)
        self.y = np.random.uniform(0, 1)

    def distance(self, other):
        # Euclidean distance between two fireflies
        return np.sqrt(
            (self.x - other.x)**2 +
            (self.y - other.y)**2
        )

    def flash(self, time):
        alpha = 0.1

        observed_period = time - self.time_of_previous_flash

        self.period = (
            (1 - alpha) * self.period
            + alpha * observed_period
        )

        self.next_flash = time + self.period
        self.time_of_previous_flash = time

    def respond(self, time):

        # Calculate phase based on the natural period
        phase = (time - self.time_of_previous_flash) / self.period
    
        phase = max(0, min(1, phase))
    
        # Calculate the natural expected flashing time
        expected_flash = self.time_of_previous_flash + self.period
    
        # Apply the impact relative to the natural flashing time
        self.next_flash = (
            expected_flash
            + Responsiveness * self.period * impact(phase)
        )

        # Prevent scheduling a flash in the past
        self.next_flash = max(time, self.next_flash)


# Create fireflies with random initial periods
fireflies = [
    Firefly(period=np.random.uniform(1.0, 1.2))
    for i in range(num_fireflies)
]

time = 0.0

# Initialize histories
flash_history = [[] for i in range(num_fireflies)]
period_history = [[] for i in range(num_fireflies)]
time_history = []

# Record initial periods
time_history.append(time)

for i in range(num_fireflies):
    period_history[i].append(fireflies[i].period)


# Event-driven simulation
while True:

    # Find the index of the next firefly to flash
    i = min(range(num_fireflies),
            key=lambda i: fireflies[i].next_flash)

    # Jump directly to its flashing time
    time = fireflies[i].next_flash

    if time > max_time:
        break

    # Flash the selected firefly
    fireflies[i].flash(time)
    flash_history[i].append(time)

    # Apply the impact to nearby fireflies
    for j in range(num_fireflies):

        # A firefly cannot respond to its own flash
        if i != j:

            # Check whether the firefly is within vision distance
            if fireflies[i].distance(fireflies[j]) <= vision_distance:

                # Do not modify a flash that is already due
                if fireflies[j].next_flash > time:
                    fireflies[j].respond(time)

    # Record the current periods
    time_history.append(time)

    for j in range(num_fireflies):
        period_history[j].append(fireflies[j].period)

# Plot firefly periods over time
plt.figure(figsize=(10, 5))

for i in range(num_fireflies):
    plt.step(
        time_history,
        period_history[i],
        where="post",
        label=f"Firefly {i + 1}"
    )

plt.xlabel("Time")
plt.ylabel("Period")
plt.title("Firefly Periods Over Time")
plt.legend()
plt.grid()
plt.show()


# In[97]:


plt.figure(figsize=(7, 7))

for i, f in enumerate(fireflies):

    # Plot the firefly's location
    plt.scatter(f.x, f.y, s=80, color="green")

    # Label the firefly
    plt.text(f.x + 0.015, f.y + 0.015, str(i + 1))

plt.xlim(0, 1)
plt.ylim(0, 1)

plt.xlabel("X Coordinate")
plt.ylabel("Y Coordinate")
plt.title("Firefly Locations")

plt.gca().set_aspect("equal")
plt.grid()
plt.show()


# In[ ]:




