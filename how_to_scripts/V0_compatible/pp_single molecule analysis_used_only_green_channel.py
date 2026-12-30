"""
Purpose:
    Basic example of a Papylio analysis workflow.

Papylio version:
    V0

Type:
     User example with specific selection steps and single-channel use

Notes:
    Adapt the experiment path and file selection before running.
    Source: user AS, august 2026
"""



# Import statements
from pathlib2 import Path
import papylio as pp
import numpy as np


experiment_path = Path(r'C:\anypath')
exp = pp.Experiment(experiment_path)
exp.print_files()


file_selection = exp.files.select('FOV')

# Set as single channel_green
for file in file_selection:
    file.movie.channels = [file.movie.channels[0]]
    file.movie.channel_arrangement = np.array([[[0]]])

#Background subtraction
# file_selection.movie.determine_spatial_background_correction()

### Molecule localization - test on one file
test_file = file_selection[0]  # Change number to the desired file number

# test_file.find_coordinates()
# test_file.show_coordinates_in_image(vmax=500)
# test_file.extract_traces()

#Visualise Quenching traces #Cy5
# test_file.show_traces(plot_variables=['intensity'], ylims=[(-1000, 20000)], colours=[('g','r')])
test_file.show_traces()

# Molecule localization - apply to all files
# file_selection.find_coordinates()

# Trace extraction
# file_selection.extract_traces()
