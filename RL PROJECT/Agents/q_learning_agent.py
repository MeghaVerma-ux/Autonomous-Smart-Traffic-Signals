
import os
import csv
import random
import traci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, "Simulation", "simulation.sumocfg")
RESULTS = os.path.join(ROOT, "Results")
os.makedirs(RESULTS, exist_ok=True)

random.seed(42)

GREEN_PHASES = [0, 2]
YELLOW_PHASES = [1, 3]
MIN_GREEN = 10
CHECK_EVERY = 5
ALPHA = 0.1
GAMMA = 0.9
EPSILON = 0.1

Q = {}
last_state = None
last_action = None
last_reward = 0
green_time = 0
last_phase = -1
decisions = 0
wait_sum = 0
queue_sum = 0
samples = 0

def get_state():
    lanes = set(traci.lane.getIDList())
    groups = [
        ["-E1_0", "-E3_0"],
        ["-E2_0", "-E0_0"],
    ]
    counts = [
        sum(
            traci.lane.getLastStepHaltingNumber(lane)
            for lane in group if lane in lanes
        )
        for group in groups
    ]
    return min(counts[0] // 3, 5), min(counts[1] // 3, 5)

def choose_action(state):
    if state not in Q:
        Q[state] = [0.0, 0.0]
    if random.random() < EPSILON:
        return random.randint(0, 1)
    return max(range(2), key=lambda a: Q[state][a])

traci.start([
    "sumo-gui", "-c", CONFIG,
    "--no-step-log", "true"
])

if "J0" not in traci.trafficlight.getIDList():
    traci.close()
    raise RuntimeError("Traffic light J0 not found")

while traci.simulation.getMinExpectedNumber() > 0:
    traci.simulationStep()

    vehicles = traci.vehicle.getIDList()
    lanes = traci.lane.getIDList()

    wait_sum += sum(
        traci.vehicle.getWaitingTime(v) for v in vehicles
    )
    queue_sum += sum(
        traci.lane.getLastStepHaltingNumber(lane)
        for lane in lanes if not lane.startswith(":")
    )
    samples += 1

    phase = traci.trafficlight.getPhase("J0")

    if phase != last_phase:
        green_time = 0
        last_phase = phase

    if phase in YELLOW_PHASES or phase not in GREEN_PHASES:
        continue

    green_time += 1
    if green_time < MIN_GREEN or green_time % CHECK_EVERY != 0:
        continue

    state = get_state()
    action = choose_action(state)

    reward = -sum(state)
    if last_state is not None:
        old_q = Q.setdefault(last_state, [0.0, 0.0])
        future = max(Q.setdefault(state, [0.0, 0.0]))
        old_q[last_action] += ALPHA * (
            last_reward + GAMMA * future - old_q[last_action]
        )

    last_state = state
    last_action = action
    last_reward = reward

    desired_phase = GREEN_PHASES[action]
    if desired_phase != phase:
        yellow = 1 if phase == 0 else 3
        traci.trafficlight.setPhase("J0", yellow)
        decisions += 1

if last_state is not None:
    Q[last_state][last_action] += ALPHA * (
        last_reward - Q[last_state][last_action]
    )

arrived = traci.simulation.getArrivedNumber()
teleports = traci.simulation.getStartingTeleportNumber()
traci.close()

avg_wait = wait_sum / samples if samples else 0
avg_queue = queue_sum / samples if samples else 0

out_file = os.path.join(RESULTS, "q_learning_results.csv")
with open(out_file, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "arrived", "teleports", "average_waiting_measure",
        "average_queue", "decisions", "q_states"
    ])
    writer.writerow([
        arrived, teleports, round(avg_wait, 3),
        round(avg_queue, 3), decisions, len(Q)
    ])

print("Q-Learning prototype completed!")
print("Arrived:", arrived)
print("Teleports:", teleports)
print("Average waiting measure:", round(avg_wait, 3))
print("Average queue:", round(avg_queue, 3))
print("Decisions:", decisions)
print("Q-table states:", len(Q))
print("Saved:", out_file)

