from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import ttest_ind

# Lab2_data is next to the COGMO_LAB folder.
data_folder = Path(__file__).resolve().parent.parent / "Lab2_data"

# Each row is one image; each column is one voxel.
responses = np.loadtxt(
    data_folder / "NeuralResponses_S1.txt",
    delimiter=",",
    skiprows=1,
    encoding="utf-8-sig",
)

print(f"Response table shape: {responses.shape}")

# Compare the 100-voxel pattern of every image with every other image.
similarity = np.corrcoef(responses)
rdm = 1 - similarity
np.fill_diagonal(rdm, 0)

print(f"RDM shape: {rdm.shape}")
print(f"RDM minimum: {rdm.min():.3f}; maximum: {rdm.max():.3f}")

fig, ax = plt.subplots(figsize=(7, 6))
image = ax.imshow(
    rdm,
    cmap="viridis",
    vmin=0,
    vmax=2,
    interpolation="nearest",
)
fig.colorbar(image, ax=ax, label="Dissimilarity (1 - Pearson r)")
ax.set_xlabel("Image number")
ax.set_ylabel("Image number")
ax.set_title("Neural RDM (subject 1)")
fig.tight_layout()

output_file = Path(__file__).resolve().parent / "lab2_q3a.png"
fig.savefig(output_file, dpi=300)
print(f"Q3A figure saved to: {output_file}")

# plt.show()

# Q3B: Compare image pairs with the same versus different animacy.
categories = np.loadtxt(
    data_folder / "CategoryVectors.txt",
    delimiter=",",
    skiprows=1,
    encoding="utf-8-sig",
)
animacy = categories[:, 0]  # 1 = animate; 0 = inanimate

row_indices, column_indices = np.triu_indices(len(animacy), k=1)
same_category = animacy[row_indices] == animacy[column_indices]

same_dissimilarity = rdm[
    row_indices[same_category],
    column_indices[same_category],
]
different_dissimilarity = rdm[
    row_indices[~same_category],
    column_indices[~same_category],
]

print(f"Same-category pairs: {len(same_dissimilarity)}")
print(f"Different-category pairs: {len(different_dissimilarity)}")
print(f"Same-category mean dissimilarity: {same_dissimilarity.mean():.4f}")
print(f"Different-category mean dissimilarity: {different_dissimilarity.mean():.4f}")

result = ttest_ind(
    same_dissimilarity,
    different_dissimilarity,
    equal_var=True,
    alternative="two-sided",
)
print(f"Q3B t = {result.statistic:.4f}, p = {result.pvalue:.6g}")

# Q3C: Plot mean correlations for same and different animacy pairs.
same_correlations = 1 - same_dissimilarity
different_correlations = 1 - different_dissimilarity

groups = [same_correlations, different_correlations]
group_means = [values.mean() for values in groups]
group_sems = [
    np.std(values, ddof=1) / np.sqrt(len(values))
    for values in groups
]

print(f"Same-category mean correlation: {group_means[0]:.4f}")
print(f"Different-category mean correlation: {group_means[1]:.4f}")

fig2, ax2 = plt.subplots(figsize=(7, 5))
ax2.bar(
    ["Same animacy", "Different animacy"],
    group_means,
    yerr=group_sems,
    capsize=6,
)
ax2.axhline(0, color="black", linewidth=1)
ax2.set_ylabel("Mean Pearson correlation (r)")
ax2.set_title("Neural similarity of image pairs")
fig2.tight_layout()

output_file_3c = Path(__file__).resolve().parent / "lab2_q3c.png"
fig2.savefig(output_file_3c, dpi=300)
print(f"Q3C figure saved to: {output_file_3c}")

# plt.show()

import csv

with (data_folder / "BehaviourRDM.csv").open(
    encoding="utf-8-sig", newline=""
) as file:
    reader = csv.reader(file)
    for i in range(3):
        row = next(reader)
        print(f"BehaviourRDM row {i + 1}: {len(row)} columns; first five: {row[:5]}")