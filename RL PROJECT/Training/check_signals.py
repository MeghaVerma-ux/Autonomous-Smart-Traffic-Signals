
import xml.etree.ElementTree as ET

root = ET.parse("Simulation/intersection.net.xml").getroot()

junction = next(
    j for j in root.findall("junction")
    if j.get("id") == "J0"
)

logic = next(
    t for t in root.findall("tlLogic")
    if t.get("id") == "J0"
)

requests = {
    int(r.get("index")): r.get("foes", "")
    for r in junction.findall("request")
}

print("Checking traffic-light phases...\n")

for number, phase in enumerate(logic.findall("phase")):
    state = phase.get("state", "")
    green = [
        i for i, signal in enumerate(state)
        if signal in "Gg"
    ]

    conflicts = []
    for i in green:
        for k in green:
            if k <= i:
                continue

            foes = requests.get(i, "")
            position = len(foes) - 1 - k

            if 0 <= position < len(foes) and foes[position] == "1":
                conflicts.append((i, k))

    print(
        f"Phase {number}: duration={phase.get('duration')}s, "
        f"green={green}, conflicts={conflicts}"
    )
