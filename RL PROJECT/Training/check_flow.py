
import traci

traci.start([
    "sumo", "-c", "Simulation/simulation.sumocfg",
    "--no-step-log", "true"
])

checkpoints = {100, 200, 300, 400, 500, 600}
last_report = 0

while traci.simulation.getMinExpectedNumber() > 0:
    traci.simulationStep()
    now = int(traci.simulation.getTime())

    if now in checkpoints and now != last_report:
        print(
            "Time:", now,
            "| Active:", len(traci.vehicle.getIDList()),
            "| Arrived:", traci.simulation.getArrivedNumber(),
            "| Waiting vehicles:", sum(
                1 for v in traci.vehicle.getIDList()
                if traci.vehicle.getWaitingTime(v) > 0
            )
        )
        last_report = now

traci.close()
print("Flow diagnostic complete.")
