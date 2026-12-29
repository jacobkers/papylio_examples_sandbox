
"""
Papylio V0.13.1
Single-channel fluorescence analysis

Workflow:
    1. Load experiment
    2. Configure single emission channel
    3. Background subtraction
    4. Molecule localization
    5. Trace extraction
    6. Visualize intensity traces
    7. Plot intensity histogram
"""

from pathlib import Path

import papylio as pp
import numpy as np
import matplotlib.pyplot as plt


# ============================================================
# 1. USER SETTINGS
# ============================================================


# Which channel in the original movie?
# 0 = first channel (e.g. green)
# 1 = second channel (e.g. red)
channel_index = 0

# File selection
first_file = 0
last_file = 1              # Exclusive

# Processing settings
RUN_FULL_BATCH = False

# Background subtraction
DO_BACKGROUND_CORRECTION = True

# Histogram settings
histogram_bins = 100


# ============================================================
# 2. LOAD EXPERIMENT
# ============================================================

exp = pp.Experiment()
exp.print_files()

file_selection = exp.files[first_file:last_file]

print(f"Selected {len(file_selection)} files")


# ============================================================
# 3. CONFIGURE SINGLE CHANNEL
# ============================================================

for file in file_selection:

    file.movie.channels = file.movie.channels[
        channel_index:channel_index + 1
    ]

    file.movie.channel_arrangement = np.array([[[0]]])

print("Single-channel configuration applied")


# ============================================================
# 4. BACKGROUND SUBTRACTION
# ============================================================

if DO_BACKGROUND_CORRECTION:

    for file in file_selection:

        file.movie.determine_spatial_background_correction(
            method="median_filter",
            size=20
        )

print("Background correction completed")


# ============================================================
# 5. MOLECULE LOCALIZATION
# ============================================================

test_file = file_selection[0]

# First inspect localization on one file
test_file.find_coordinates()

test_file.show_coordinates_in_image()


# ============================================================
# 6. TRACE EXTRACTION
# ============================================================

if RUN_FULL_BATCH:

    # Process all selected files
    file_selection.find_coordinates()
    file_selection.extract_traces()

else:

    # Process only the test file
    test_file.extract_traces()


# ============================================================
# 7. VISUALIZE INTENSITY TRACES
# ============================================================

test_file.show_traces(plot_variables=['intensity'],
                          ylims=[(0, 35000)],
                          colours=[('green', 'red')])

# ============================================================
# 8. PLOT INTENSITY HISTOGRAM
# ============================================================

# Retrieve intensity data for the first channel
intensity = test_file.intensity.isel(channel=0)

# Convert to a NumPy array
intensity_values = np.asarray(intensity.values)

# Flatten molecule and frame dimensions
intensity_values = intensity_values.ravel()

# Remove NaN and infinite values
intensity_values = intensity_values[
    np.isfinite(intensity_values)
]

# Plot histogram
plt.figure(figsize=(7, 5))

plt.hist(
    intensity_values,
    bins=histogram_bins,
    color="steelblue",
    edgecolor="black",
    linewidth=0.4
)

plt.xlabel("Fluorescence intensity (a.u.)")
plt.ylabel("Number of observations")
plt.title("Single-channel intensity histogram")

plt.tight_layout()
plt.show()


print("Analysis completed")
