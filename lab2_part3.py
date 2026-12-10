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
    vmin=0.8,
    vmax=1.2,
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

# Q3C: Plot the unique-pair dissimilarities used in the t-test.
groups = [same_dissimilarity, different_dissimilarity]
group_means = [values.mean() for values in groups]
group_sems = [
    np.std(values, ddof=1) / np.sqrt(len(values))
    for values in groups
]

print(f"Same-category mean dissimilarity: {group_means[0]:.4f}")
print(f"Different-category mean dissimilarity: {group_means[1]:.4f}")

fig2, ax2 = plt.subplots(figsize=(7, 5))
ax2.bar(
    ["Same animacy", "Different animacy"],
    group_means,
    yerr=group_sems,
    capsize=6,
)
ax2.set_ylabel("Mean dissimilarity (1 - Pearson r)")
ax2.set_title("Neural dissimilarity by animacy")
fig2.tight_layout()

output_file_3c = Path(__file__).resolve().parent / "lab2_q3c.png"
fig2.savefig(output_file_3c, dpi=300)
print(f"Q3C figure saved to: {output_file_3c}")

# plt.show()

# Q3D: Correlate the behavioral and fMRI RDMs using unique pairs only.
behaviour_rdm = np.genfromtxt(
    data_folder / "BehaviourRDM.csv",
    delimiter=",",
    skip_header=1,
    encoding="utf-8-sig",
)[:, 1:]

if behaviour_rdm.shape != rdm.shape:
    raise ValueError(
        f"Expected an {rdm.shape} behavioral RDM, got {behaviour_rdm.shape}."
    )


def unique_pairs(matrix, image_indices):
    """Return the upper-triangle values for a selected set of images."""
    submatrix = matrix[np.ix_(image_indices, image_indices)]
    rows, columns = np.triu_indices(len(image_indices), k=1)
    return submatrix[rows, columns]


def rdm_correlation(image_indices):
    neural_values = unique_pairs(rdm, image_indices)
    behavioral_values = unique_pairs(behaviour_rdm, image_indices)
    return np.corrcoef(neural_values, behavioral_values)[0, 1]


all_images = np.arange(len(animacy))
animate_images = np.flatnonzero(animacy == 1)
inanimate_images = np.flatnonzero(animacy == 0)

all_r = rdm_correlation(all_images)
animate_r = rdm_correlation(animate_images)
inanimate_r = rdm_correlation(inanimate_images)

print(f"Q3D all categories: r = {all_r:.4f}")
print(f"Q3D animate only: r = {animate_r:.4f}")
print(f"Q3D inanimate only: r = {inanimate_r:.4f}")
