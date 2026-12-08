from pathlib import Path
import csv
from statistics import mean, stdev
from math import sqrt

# The data folder is next to the COGMO_LAB folder.
data_folder = Path(__file__).resolve().parent.parent / "Lab2_data"


def load_numeric_table(filename):
    """Read a comma-separated file and skip its first row (column names)."""
    file_path = data_folder / filename

    with file_path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        next(reader)  # Skip the header row
        return [
            [float(value) for value in row]
            for row in reader
            if row
        ]


# One row = one image. Each response row contains 100 voxel values.
responses = load_numeric_table("NeuralResponses_S1.txt")
categories = load_numeric_table("CategoryVectors.txt")

if len(responses) != len(categories):
    raise ValueError("The response and category files have different numbers of images.")

animate = []
inanimate = []

for image_responses, image_categories in zip(responses, categories):
    image_mean = mean(image_responses)  # Average across 100 voxels
    animacy = image_categories[0]      # First category column: Var1

    if animacy == 1:
        animate.append(image_mean)
    elif animacy == 0:
        inanimate.append(image_mean)
    else:
        raise ValueError(f"Unexpected animacy value: {animacy}")

if len(animate) != 44 or len(inanimate) != 44:
    raise ValueError("Expected 44 animate and 44 inanimate images.")

group_means = [mean(animate), mean(inanimate)]
group_sems = [
    stdev(animate) / sqrt(len(animate)),
    stdev(inanimate) / sqrt(len(inanimate)),
]

print(f"Images: {len(responses)}; voxels per image: {len(responses[0])}")
print(f"Animate: n=44, mean={group_means[0]:.4f}, SEM={group_sems[0]:.4f}")
print(f"Inanimate: n=44, mean={group_means[1]:.4f}, SEM={group_sems[1]:.4f}")

# Make the bar plot required for Question 1A.
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(6, 4))
ax.bar(
    ["Animate", "Inanimate"],
    group_means,
    yerr=group_sems,
    capsize=6,
    color=["#4C78A8", "#F58518"],
)
ax.set_ylabel("Mean voxel response")
ax.set_title("Mean response by image category")
fig.tight_layout()

output_file = Path(__file__).resolve().parent / "lab2_q1a.png"
fig.savefig(output_file, dpi=300)
# plt.show()

print(f"Figure saved to: {output_file}")

from scipy.stats import t as t_distribution


def paired_t_test(group_a, group_b):
    """Calculate a paired t statistic and its two-sided p-value."""
    if len(group_a) != len(group_b):
        raise ValueError("Both groups must contain the same number of values.")

    differences = [
        a - b for a, b in zip(group_a, group_b)
    ]
    n = len(differences)

    mean_difference = mean(differences)
    sd_difference = stdev(differences)

    t_value = mean_difference / (sd_difference / sqrt(n))
    df = n - 1
    p_value = 2 * t_distribution.sf(abs(t_value), df)

    return t_value, df, p_value


t_value, df, p_value = paired_t_test(animate, inanimate)
conclusion = "significant" if p_value < 0.05 else "not significant"

print(f"t({df}) = {t_value:.3f}, p = {p_value:.4g}, this is {conclusion}.")

# Question 1C: compare the two conditions within each voxel.
voxel_differences = []

for voxel_index in range(100):
    animate_values = [
        response[voxel_index]
        for response, category in zip(responses, categories)
        if category[0] == 1
    ]
    inanimate_values = [
        response[voxel_index]
        for response, category in zip(responses, categories)
        if category[0] == 0
    ]

    difference = mean(animate_values) - mean(inanimate_values)
    voxel_differences.append(difference)

fig2, ax2 = plt.subplots(figsize=(9, 4))
ax2.bar(range(1, 21), voxel_differences[:20])
ax2.axhline(0, color="black", linewidth=1)
ax2.set_xticks(range(1, 21))
ax2.set_xlabel("Voxel number")
ax2.set_ylabel("Animate − inanimate mean response")
ax2.set_title("Response differences for the first 20 voxels")
fig2.tight_layout()

output_file_1c = Path(__file__).resolve().parent / "lab2_q1c.png"
fig2.savefig(output_file_1c, dpi=300)
# plt.show()

print(f"Question 1C figure saved to: {output_file_1c}")