
import numpy as np
import matplotlib.pyplot as plt
from scipy.special import gamma

# ==========================================
# 1. PARAMETERS
# ==========================================

AREA_SIZE = 100
NUM_SENSORS = 10
SENSING_RADIUS = 15

NUM_NESTS = 25
MAX_ITERATIONS = 50
PA = 0.25          # Probability of abandoning a nest

GRID_RESOLUTION = 2

# ==========================================
# 2. CREATE MONITORING AREA
# ==========================================

x = np.arange(0, AREA_SIZE + 1, GRID_RESOLUTION)
y = np.arange(0, AREA_SIZE + 1, GRID_RESOLUTION)

X, Y = np.meshgrid(x, y)

# ==========================================
# 3. GENERATE RANDOM SENSOR POSITIONS
# ==========================================

def generate_sensors():

    sensors = np.random.uniform(
        0, AREA_SIZE, (NUM_SENSORS, 2)
    )

    return sensors

# ==========================================
# 4. CALCULATE COVERAGE PERCENTAGE
# ==========================================

def calculate_coverage(sensors):

    covered = np.zeros(X.shape, dtype=bool)

    for sx, sy in sensors:

        distance = np.sqrt(
            (X - sx)**2 + (Y - sy)**2
        )

        covered |= (distance <= SENSING_RADIUS)

    coverage = np.sum(covered) / covered.size * 100

    return coverage

# ==========================================
# 5. LEVY FLIGHT
# ==========================================

def levy_flight():

    beta = 1.5

    sigma = (
        gamma(1 + beta) * np.sin(np.pi * beta / 2)
        /
        (gamma((1 + beta) / 2) * beta *
         2**((beta - 1) / 2))
    ) ** (1 / beta)

    u = np.random.normal(0, sigma, (NUM_SENSORS, 2))
    v = np.random.normal(0, 1, (NUM_SENSORS, 2))

    step = u / (np.abs(v) ** (1 / beta))

    return 0.01 * step

# ==========================================
# 6. INITIALIZE CUCKOO NESTS
# ==========================================

nests = [
    generate_sensors()
    for _ in range(NUM_NESTS)
]

fitness = [
    calculate_coverage(nest)
    for nest in nests
]

best_index = np.argmax(fitness)

best_nest = nests[best_index].copy()
best_coverage = fitness[best_index]

initial_sensors = nests[0].copy()
initial_coverage = calculate_coverage(initial_sensors)

print("Initial Coverage:", round(initial_coverage, 2), "%")

# ==========================================
# 7. CUCKOO SEARCH ALGORITHM
# ==========================================

coverage_history = []

for iteration in range(MAX_ITERATIONS):

    # Generate new solutions using Levy Flight

    for i in range(NUM_NESTS):

        new_nest = nests[i] + levy_flight()

        # Keep sensors inside monitoring area

        new_nest = np.clip(
            new_nest, 0, AREA_SIZE
        )

        new_coverage = calculate_coverage(new_nest)

        # Select better solution

        if new_coverage > fitness[i]:

            nests[i] = new_nest
            fitness[i] = new_coverage

    # Abandon worst nests

    num_abandon = int(PA * NUM_NESTS)

    worst_indices = np.argsort(fitness)[:num_abandon]

    for i in worst_indices:

        nests[i] = generate_sensors()
        fitness[i] = calculate_coverage(nests[i])

    # Update best solution

    best_index = np.argmax(fitness)

    if fitness[best_index] > best_coverage:

        best_nest = nests[best_index].copy()
        best_coverage = fitness[best_index]

    coverage_history.append(best_coverage)

    print(
        f"Iteration {iteration + 1}: "
        f"Coverage = {best_coverage:.2f}%"
    )

# ==========================================
# 8. DISPLAY OPTIMAL SENSOR POSITIONS
# ==========================================

print("\nOptimal Sensor Positions:")

for i, (sx, sy) in enumerate(best_nest):

    print(
        f"Sensor {i + 1}: "
        f"({sx:.2f}, {sy:.2f})"
    )

# ==========================================
# 9. COMPARE INITIAL AND OPTIMIZED COVERAGE
# ==========================================

print("\n========== RESULTS ==========")

print(
    "Initial Coverage:",
    round(initial_coverage, 2), "%"
)

print(
    "Optimized Coverage:",
    round(best_coverage, 2), "%"
)

print(
    "Coverage Improvement:",
    round(best_coverage - initial_coverage, 2),
    "%"
)

# ==========================================
# 10. VISUALIZE SENSOR DEPLOYMENT
# ==========================================

def plot_sensors(sensors, title):

    plt.figure(figsize=(8, 8))

    plt.xlim(0, AREA_SIZE)
    plt.ylim(0, AREA_SIZE)

    plt.xlabel("X Coordinate (m)")
    plt.ylabel("Y Coordinate (m)")

    plt.title(title)

    plt.grid(True)

    for i, (sx, sy) in enumerate(sensors):

        circle = plt.Circle(
            (sx, sy),
            SENSING_RADIUS,
            fill=False,
            linestyle='--'
        )

        plt.gca().add_patch(circle)

        plt.scatter(sx, sy, s=50)

        plt.text(sx + 1, sy + 1, f"S{i+1}")

    plt.gca().set_aspect('equal')

    plt.show()

# Initial Deployment

plot_sensors(
    initial_sensors,
    "Initial Random Sensor Deployment"
)

# Optimized Deployment

plot_sensors(
    best_nest,
    "Optimized Sensor Deployment using Cuckoo Search"
)

# ==========================================
# 11. COVERAGE IMPROVEMENT GRAPH
# ==========================================

plt.figure(figsize=(8, 5))

plt.plot(
    range(1, MAX_ITERATIONS + 1),
    coverage_history,
    marker='o'
)

plt.xlabel("Iterations")
plt.ylabel("Best Coverage (%)")

plt.title("Cuckoo Search Convergence")

plt.grid(True)

plt.show()