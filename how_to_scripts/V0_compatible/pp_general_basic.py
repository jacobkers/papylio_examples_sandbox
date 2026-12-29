"""
Purpose:
    Basic example of a Papylio analysis workflow, slightly edited

Papylio version:
    V0

Notes:
    Adapt the experiment path and file selection before running.
"""



#
# Jacob'25

#%% cell 1: setup local -------------------------
import sys
import os
# Build path to utils/
module_dir = os.path.abspath(os.path.join("..", "papylio_kers"))
# Add to sys.path
if module_dir not in sys.path:
    sys.path.append(module_dir)
print(module_dir)

#%% cell 1: Import & settings
import papylio as pp

# Experiment import
exp = pp.Experiment()
exp.print_files()

#%% cell 2: Emission channel mapping
mapping_file_index = 0
mapping_file = exp.files[mapping_file_index]
mapping_file.perform_mapping()
figure, axis = mapping_file.show_image()
mapping_file.mapping.show(axis=axis, show_source=True)

#%% cell 3: File selection
file_selection = exp.files[2:10]  # Selection of files: change to the desired file range

#%% cell 4: Background subtraction
file_selection.movie.determine_spatial_background_correction()

#%% cell 5: Molecule localization - test on one file
test_file = file_selection[0]  # Change number to the desired file number
test_file.find_coordinates()
test_file.show_coordinates_in_image()

#%% cell 6: Molecule localization - apply to all files
file_selection.find_coordinates()

#%% cell 7: Trace extraction
file_selection.extract_traces()

#%% cell 8: Show traces per molecule
test_file = file_selection[0]  # Change number to the desired file number
test_file.show_traces(plot_variables=['intensity', 'FRET'],
                     ylims=[(0, 35000), (0, 1)],
                     colours=[('green', 'red'), ('blue')])
#%% cell 9: plot grouped traces
from matplotlib import pyplot as plt
plt.close('all')
import numpy as np
molecule_indices = np.arange(0,50)
test_file.intensity.sel(molecule=molecule_indices).plot(x='time', hue='channel', row='molecule', col_wrap=5)
plt.show()