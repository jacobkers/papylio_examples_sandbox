"""
Purpose:
    Basic example of a Papylio analysis workflow.

Papylio version:
    V0

Type:
     User example with specific selection steps and single-channel use

Notes:
    Adapt the experiment path and file selection before running.
"""



# Import statements
from pathlib2 import Path
import papylio as pp
import matplotlib.pyplot as plt
import tqdm
import numpy as np
import xarray as xr
import random
import matplotlib as mpl
import sys
import joblib
import seaborn as sns
from papylio.plugins.sequencing.sequence_generation import generate_sequences
import os

experiment_path = r'C:\anypath'
exp = pp.Experiment(experiment_path)
exp.print_files()


file_selection = exp.files
file_selection = exp.files[6:3006]

# Set as single channel_red
for file in file_selection:
    file.movie.channels = file.movie.channels[1:]
    file.movie.channel_arrangement = np.array([[[0, ]]])

#Background subtraction
file_selection.movie.determine_spatial_background_correction()

### Molecule localization - test on one file
test_file = file_selection[100]  # Change number to the desired file number
test_file.movie.determine_spatial_background_correction()
test_file.find_coordinates()
test_file.show_coordinates_in_image(vmax=100)
test_file.extract_traces()

#Visualise Quenching traces #Cy5
test_file.show_traces(plot_variables=['intensity'], ylims=[(-100, 3000)], colours=[('r')])

# # Molecule localization - apply to all files
# file_selection.find_coordinates()
#
# # Trace extraction
# file_selection.extract_traces()
file_selection = exp.files[2338:3006]
# Looped
for file in file_selection:
    file.find_coordinates()
    file.extract_traces()


#-------------------------------------------
#Add time variable to the metadata if the traces dont show up for all 60s
time = test_file.time
time[:] = np.arange(0,60,0.1)
test_file.set_variable(time)

#for all files in file_selection
for file in file_selection:
    time = file.time
    time[:] = np.arange(0,60,0.1)
    file.set_variable(time)

#-----------------------------------

file_selection = exp.files[2837:3006]
file_selection.parallel.find_coordinates()