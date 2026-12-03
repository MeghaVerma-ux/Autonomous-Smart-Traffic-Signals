
import os
import traci

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, "Simulation", "simulation.sumocfg")
TLS = "J0"

GREEN_PHASES = [0, 2, 4, 6, 8, 10]
YELLOW_PHASES = [1, 3, 5, 7, 9, 11]

traci.start([
    "sumo-gui", "-c", CONFIG,
    "--no-step-log", "true"
])

priority_activated = False
priority_steps = 0

while traci.simulation.getMinExpectedNumber() > 0:
    traci.simulationStep()

    vehicles = traci.vehicle.getIDList()
    phase = traci.trafficlight.getPhase(TLS)

    # Check whether the ambulance is in the simulation
    if "ambulance_1" not in vehicles:
        continue

    # Ambulance route: north_south, served by phase 0
    if phase == 0:
        priority_activated = True
        priority_steps += 1
        continue

    if phase in GREEN_PHASES:
        yellow_phase = phase + 1
        traci.trafficlight.setPhase(TLS, yellow_phase)
        priority_activated = True
        print("Emergency detected: changing to yellow")

    elif phase in YELLOW_PHASES:
        next_switch = traci.trafficlight.getNextSwitch(TLS)
        now = traci.simulation.getTime()

        if next_switch <= now + 1:
            traci.trafficlight.setPhase(TLS, 0)
            print("Ambulance priority: phase 0 activated")

        priority_activated = True

traci.close()

print("Ambulance priority test completed!")
print("Priority activated:", priority_activated)
print("Priority green steps:", priority_steps)
