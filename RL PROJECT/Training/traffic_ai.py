
import os
import csv
import traci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, "Simulation", "simulation.sumocfg")
RESULTS = os.path.join(ROOT, "Results")

os.makedirs(RESULTS, exist_ok=True)

traci.start([
    "sumo",
    "-c", CONFIG,
    "--no-step-log", "true"
])

waiting_total = 0
queue_total = 0
samples = 0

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

arrived = traci.simulation.getArrivedNumber()
teleports = traci.simulation.getStartingTeleportNumber()

traci.close()

avg_wait = waiting_total / samples if samples else 0
avg_queue = queue_total / samples if samples else 0

output = os.path.join(RESULTS, "fixed_results.csv")

with open(output, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "arrived", "teleports",
        "average_waiting_measure", "average_queue"
    ])
    writer.writerow([
        arrived, teleports,
        round(avg_wait, 3), round(avg_queue, 3)
    ])

print("Fixed-time baseline completed!")
print("Vehicles arrived:", arrived)
print("Teleports:", teleports)
print("Average waiting measure:", round(avg_wait, 3))
print("Average queue:", round(avg_queue, 3))
print("Results saved to:", output)
