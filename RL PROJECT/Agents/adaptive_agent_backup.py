
import os
import csv
import traci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, "Simulation", "simulation.sumocfg")
RESULTS = os.path.join(ROOT, "Results")

os.makedirs(RESULTS, exist_ok=True)

traci.start([
    "sumo", "-c", CONFIG,
    "--no-step-log", "true"
])

tls_ids = traci.trafficlight.getIDList()

if not tls_ids:
    traci.close()
    raise RuntimeError("No traffic light found!")

tls = tls_ids[0]

waiting_total = 0
queue_total = 0
samples = 0
decisions = 0

while traci.simulation.getMinExpectedNumber() > 0:
    traci.simulationStep()

    vehicles = traci.vehicle.getIDList()

    waiting_total += sum(
        traci.vehicle.getWaitingTime(v)
        for v in vehicles
    )

    queue_total += sum(
        traci.lane.getLastStepHaltingNumber(lane)
        for lane in traci.lane.getIDList()
    )

    samples += 1

    if traci.simulation.getTime() % 10 == 0:
        links = traci.trafficlight.getControlledLinks(tls)
        state = traci.trafficlight.getRedYellowGreenState(tls)

        counts = [0, 0]

        for i, link_group in enumerate(links):
            if i >= len(state):
                continue

            if state[i] not in "Gg":
                continue

            for link in link_group:
                if link:
                    lane = link[0]
                    if lane.startswith(":"):
                        continue

                    count = traci.lane.getLastStepVehicleNumber(lane)
                    counts[0 if i < len(links) // 2 else 1] += count

        # Choose the busier group only at a green phase.
        phase = traci.trafficlight.getPhase(tls)

        if phase in (0, 2):
            chosen = 0 if counts[0] >= counts[1] else 1
            target_phase = 0 if chosen == 0 else 2

            if phase != target_phase:
                traci.trafficlight.setPhase(tls, target_phase)

            traci.trafficlight.setPhaseDuration(tls, 10)
            decisions += 1

arrived = traci.simulation.getArrivedNumber()
teleports = traci.simulation.getStartingTeleportNumber()
traci.close()

avg_wait = waiting_total / samples if samples else 0
avg_queue = queue_total / samples if samples else 0

path = os.path.join(RESULTS, "adaptive_results.csv")

with open(path, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "arrived", "teleports",
        "average_waiting_measure", "average_queue",
        "decisions"
    ])
    writer.writerow([
        arrived, teleports, round(avg_wait, 3),
        round(avg_queue, 3), decisions
    ])

print("Adaptive experiment completed!")
print("Vehicles arrived:", arrived)
print("Teleports:", teleports)
print("Average waiting measure:", round(avg_wait, 3))
print("Average queue:", round(avg_queue, 3))
print("Decisions:", decisions)
print("Saved:", path)
