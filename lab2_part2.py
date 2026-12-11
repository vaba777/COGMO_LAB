import csv
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt
import numpy as np
from sklearn import svm

# Lab2_data is next to the COGMO_LAB folder.
data_folder = Path(__file__).resolve().parent / "input/FilesForAssignment2"


def load_numeric_table(filename):
    """Read a comma-separated text file and return its numbers."""
    file_path = data_folder / filename

    with file_path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        next(reader)  # Skip the first row containing column names.
        return [
            [float(value) for value in row]
            for row in reader
            if row
        ]


responses = load_numeric_table("NeuralResponses_S2.txt")
categories = load_numeric_table("CategoryVectors.txt")

# Category 1 means animate; category 0 means inanimate.
animate = [
    response
    for response, category in zip(responses, categories)
    if category[0] == 1
]
inanimate = [
    response
    for response, category in zip(responses, categories)
    if category[0] == 0
]

print(f"Animate images: {len(animate)}")
print(f"Inanimate images: {len(inanimate)}")

# The first 22 images of each category are for training.
training_data = animate[:22] + inanimate[:22]
training_labels = [1] * 22 + [-1] * 22

# The remaining 22 images of each category are for testing.
test_data = animate[22:44] + inanimate[22:44]
test_labels = [1] * 22 + [-1] * 22

# Train a linear SVM, then ask it to predict the test labels.
model = svm.SVC(kernel="linear")
model.fit(training_data, training_labels)
predictions = model.predict(test_data)

correct = sum(
    predicted == actual
    for predicted, actual in zip(predictions, test_labels)
)
accuracy = correct / len(test_labels) * 100

print(f"Correct predictions: {correct} out of {len(test_labels)}")
print(f"Q2A decoding accuracy: {accuracy:.2f}%")

# Q2B: Compare SVM weights with response differences for the first 20 voxels.
voxel_differences = []

for voxel_index in range(20):
    animate_mean = mean(
        response[voxel_index] for response in animate
    )
    inanimate_mean = mean(
        response[voxel_index] for response in inanimate
    )
    voxel_differences.append(animate_mean - inanimate_mean)

weights = model.coef_[0][:20]

fig, ax = plt.subplots(figsize=(7, 5))
ax.scatter(voxel_differences, weights)
ax.set_xlabel("Mean response difference (animate - inanimate)")
ax.set_ylabel("SVM weight")
ax.set_title("First 20 voxels: response difference and SVM weight")
fig.tight_layout()

output_file = Path(__file__).resolve().parent / "lab2_q2b.png"
fig.savefig(output_file, dpi=300)
print(f"Q2B figure saved to: {output_file}")

# Q2C: Calculate the Pearson correlation for the 20 plotted voxels.
correlation = np.corrcoef(voxel_differences, weights)[0, 1]
print(f"Q2C Pearson r: {correlation:.4f}")

# Check the category names and the number of animate images in each category.
print("\nCategory labels:")
print((data_folder / "CategoryLabels.txt").read_text(encoding="utf-8-sig"))

print("\nCounts within the 44 animate images:")
for column_index in range(len(categories[0])):
    count = sum(
        category[column_index] == 1
        for category in categories
        if category[0] == 1
    )
    print(f"Column {column_index + 1}: {count}")

    # Q2D: Classify human versus non-human animate images.
human = [
    response
    for response, category in zip(responses, categories)
    if category[0] == 1 and category[2] == 1
]
nonhuman = [
    response
    for response, category in zip(responses, categories)
    if category[0] == 1 and category[3] == 1
]

print(f"Human images before trimming: {len(human)}")
print(f"Non-human animate images: {len(nonhuman)}")

human = human[:-4]  # Remove the last four human images.
print(f"Human images after trimming: {len(human)}")

human_training_data = human[:10] + nonhuman[:10]
human_training_labels = [1] * 10 + [-1] * 10

human_test_data = human[10:20] + nonhuman[10:20]
human_test_labels = [1] * 10 + [-1] * 10

human_model = svm.SVC(kernel="linear")
human_model.fit(human_training_data, human_training_labels)
human_predictions = human_model.predict(human_test_data)

human_correct = sum(
    predicted == actual
    for predicted, actual in zip(human_predictions, human_test_labels)
)
human_accuracy = human_correct / len(human_test_labels) * 100

print(f"Q2D correct predictions: {human_correct} out of 20")
print(f"Q2D decoding accuracy: {human_accuracy:.2f}%")