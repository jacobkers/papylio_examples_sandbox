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

experiment_path = Path(r'D:\Data\SPARXS\20260519_ThermoSPARXS_Cy3B')
exp = pp.Experiment(experiment_path)
exp.print_files()


file_selection = exp.files.select('image_')

# Set as single channel_green
for file in file_selection:
    file.movie.channels = [file.movie.channels[0]]
    file.movie.channel_arrangement = np.array([[[0]]])

#Background subtraction
file_selection.movie.determine_spatial_background_correction()

### Molecule localization - test on one file
test_file = file_selection[600]  # Change number to the desired file number

test_file.find_coordinates()
test_file.show_coordinates_in_image(vmax=500)
test_file.extract_traces()

#Visualise Quenching traces #Cy5
test_file.show_traces(plot_variables=['intensity'], ylims=[(-1000, 20000)], colours=[('g')])

# Molecule localization - apply to all files
file_selection.find_coordinates()

# Trace extraction
file_selection.extract_traces()
