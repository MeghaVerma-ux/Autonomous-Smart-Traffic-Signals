
import os
import csv
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(ROOT, "Results")

files = {
    "Fixed-time": "fixed_results.csv",
    "Adaptive": "adaptive_results.csv",
    "Q-Learning": "q_learning_results.csv",
}

data = {}

for name, filename in files.items():
    path = os.path.join(RESULTS, filename)

    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        data[name] = next(reader)

controllers = list(data.keys())

metrics = [
    ("average_waiting_measure", "Average Waiting Measure",
     "average_waiting_comparison.png"),
    ("average_queue", "Average Queue",
     "average_queue_comparison.png"),
]

for key, title, output in metrics:
    values = [float(data[name][key]) for name in controllers]

    plt.figure(figsize=(8, 5))
    bars = plt.bar(controllers, values)

    plt.title(title)
    plt.ylabel("Recorded value")
    plt.grid(axis="y", linestyle="--", alpha=0.4)

    for bar, value in zip(bars, values):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{value:.2f}",
            ha="center",
            va="bottom"
        )

    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS, output), dpi=150)
    plt.close()

print("Comparison graphs generated successfully!")
print("Saved in:", RESULTS)
print("- average_waiting_comparison.png")
print("- average_queue_comparison.png")
