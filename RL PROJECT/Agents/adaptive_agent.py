
import os
import csv
import traci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, "Simulation", "simulation.sumocfg")
RESULTS = os.path.join(ROOT, "Results")
os.makedirs(RESULTS, exist_ok=True)

TLS = "J0"
GREEN_PHASES = [0, 2]
YELLOW_PHASES = [1, 3]
MIN_GREEN = 10
CHECK_EVERY = 5

traci.start([
    "sumo-gui", "-c", CONFIG,
    "--no-step-log", "true"
])

if TLS not in traci.trafficlight.getIDList():
    traci.close()
    raise RuntimeError("Traffic light J0 not found")

incoming = {
    0: ["-E1_0", "-E3_0"],
    2: ["-E2_0", "-E0_0"],
}

wait_sum = 0
queue_sum = 0
samples = 0
decisions = 0
green_time = 0
last_phase = -1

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

    phase = traci.trafficlight.getPhase(TLS)

    if phase != last_phase:
        green_time = 0
        last_phase = phase

    if phase in YELLOW_PHASES:
        continue

    if phase not in GREEN_PHASES:
        continue

    green_time += 1

    if green_time < MIN_GREEN or green_time % CHECK_EVERY != 0:
        continue

    lane_ids = set(traci.lane.getIDList())

    demand = {}
    for green_phase, group in incoming.items():
        demand[green_phase] = sum(
            traci.lane.getLastStepHaltingNumber(lane)
            for lane in group if lane in lane_ids
        )

    other_phase = 2 if phase == 0 else 0

    if demand[other_phase] > demand[phase]:
        yellow_phase = 1 if phase == 0 else 3
        traci.trafficlight.setPhase(TLS, yellow_phase)
        decisions += 1

arrived = traci.simulation.getArrivedNumber()
teleports = traci.simulation.getStartingTeleportNumber()
traci.close()

avg_wait = wait_sum / samples if samples else 0
avg_queue = queue_sum / samples if samples else 0

out_file = os.path.join(RESULTS, "adaptive_results.csv")
with open(out_file, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "arrived", "teleports",
        "average_waiting_measure", "average_queue", "decisions"
    ])
    writer.writerow([
        arrived, teleports, round(avg_wait, 3),
        round(avg_queue, 3), decisions
    ])

print("Adaptive experiment completed!")
print("Arrived:", arrived)
print("Teleports:", teleports)
print("Average waiting measure:", round(avg_wait, 3))
print("Average queue:", round(avg_queue, 3))
print("Decisions:", decisions)
print("Saved:", out_file)

