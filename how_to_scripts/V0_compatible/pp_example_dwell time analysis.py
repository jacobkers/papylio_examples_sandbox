"""
Purpose:
    Basic example of a Papylio analysis workflow.

Papylio version:
    V0

Type:
    User example with specific selection steps
Notes:
    Adapt the experiment path and file selection before running.
    Source: user AS, august 2026
"""


# Notes userAS
# type of data by file name:
# Donor channel only - ch 2,3,6,7
# Acceptor only - ch4, ch8
# FRET- ch1, ch5
#
# sorted dataset:
# --> split these experiments into separate dirs.,
# in N:\tnw\BN\Shared\Jacob\Archana_dataset
# subdirectories contain data and papylio scripts
#
#
#
# note: plots are saved in auto-created 'Save' plot, IF you press 'S'
# note: select-by-string (as in, 'ch2|ch4')
#
# to do: walk the associated scripts to see what happens


import os

import papylio as pp
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit


### Experiment import
exp =pp.Experiment(r'C:\anypath')
exp.print_files()

### Emission channel mapping
mapping_file_index = 34
mapping_file = exp.files[mapping_file_index]

mapping_file.perform_mapping()

figure, axis = mapping_file.show_image(vmin=0, vmax=400,  cmap='gray')
mapping_file.mapping.show(axis=axis, show_source=True)



### File selection
file_selection = exp.files[3:23]  # Selection of files: change to the desired file range
file_selection = exp.files.select('ch1|ch5') #FRET

file_selection = exp.files.select('ch4|ch8') #Atto647N

# Set as single channel

for file in file_selection:
    file.movie.channels = file.movie.channels[1:]
    file.movie.channel_arrangement = np.array([[[0, ]]])

file_selection = exp.files.select('ch2|ch3|ch6|ch7') #Cy3B

# Set as single channel

for file in file_selection:
    file.movie.channels = [file.movie.channels[0]]
    file.movie.channel_arrangement = np.array([[[0]]])




### Background subtraction
file_selection.serial.movie.determine_spatial_background_correction()

### Molecule localization - test on one file
test_file = file_selection[11]  # Change number to the desired file number
test_file.find_coordinates()
test_file.show_coordinates_in_image(vmax=100)
test_file.extract_traces()

#Visualise FRET tarces
test_file.show_traces(plot_variables=['intensity', 'FRET'],
                     ylims=[(-100, 1800), (-0.5, 1.5)],
                     colours=[('green', 'red'), ('blue')])

#Visualise Quenching traces #Atto647N
test_file.show_traces(plot_variables=['intensity'], ylims=[(0, 1500)], colours=[('r')])

#Visualise Quenching traces #Cy3B
test_file.show_traces(plot_variables=['intensity'], ylims=[(0, 1500)], colours=[('g')])

### Molecule localization - apply to all files
file_selection.find_coordinates()

### Trace extraction
file_selection.extract_traces()
#

#Intensity histograms
test_file = file_selection[0]
fig, ax = plt.subplots(1, 3, figsize=(12,4)); [
    arr.plot.hist(bins=100, range=r, ax=a, color=c, alpha=0.7, label=l)
    for arr, r, a, c, l in [
        (test_file.intensity_total, (-250, 2000), ax[0], "gray", "Total"),
        (test_file.intensity.sel(channel=0, drop=True), (-250, 1500), ax[1], "green", "Cy3"),
        (test_file.intensity.sel(channel=1, drop=True), (-250, 2000), ax[2], "red", "Cy5")
    ]
]; [a.set_title(l) for a,l in zip(ax,["Total","Green","Red"])]; plt.tight_layout(); plt.show()


intensity_red_threshold_minimum = 120
intensity_total_maximum_threshold = 1500
intensity_green_minimum_threshold = 120

#For one test file

test_file = file_selection[0]
for test_file in file_selection:
    intensity_total_maximum_threshold = 1500
    intensity_total_rolling = test_file.intensity_total.rolling(frame=8, center=True).mean().dropna('frame')
    selection = (intensity_total_rolling < intensity_total_maximum_threshold).all(dim='frame')
    test_file.set_variable(selection, name='selection_intensity_total')
    # test_file.apply_selections(['selection_intensity_total'])

    intensity_red_threshold_minimum = 100
    intensity_red_intensity_rolling = (test_file.intensity.sel(channel=1, drop=True).rolling(frame=3, center=True).mean().dropna('frame'))
    selection = (intensity_red_intensity_rolling> intensity_red_threshold_minimum).any('frame')
    test_file.set_variable(selection, name='selection_intensity_red_min')
    test_file.apply_selections(['selection_intensity_total','selection_intensity_red_min'])


### Trace classification
window_size = 100
intensity_total_minimum = 120


for test_file in file_selection:
    classification = test_file.intensity_total > intensity_total_minimum
    classification = classification.astype(int).rolling(frame=window_size, center=True, min_periods=1).median().astype(bool)
    test_file.set_variable(classification, name='classification_donor_active', dims=('molecule','frame'))
    test_file.apply_classifications(classification_donor_active=-1)


### ### classification plot
test_file = file_selection[7]  # Change number to the desired file number
test_file.show_traces(plot_variables=['intensity_total', 'intensity', 'FRET', 'classification_donor_active'],
                     ylims=[(0, 1000), (0, 1000), (0, 1),  (-0.5, 1.5)],
                     colours=[('k'), ('green', 'red'), ('blue'), ('k')])

### Hidden Markov modelling
def classification_function(test_file):
    test_file.classify_hmm(variable='FRET', level='molecule')

    test_file.apply_selections(['selection_intensity_total'])
    test_file.apply_classifications(classification_donor_active=-1, classification_hmm=[None, 0, 1])

### ### classification plot
test_file = file_selection[0]  # Change number to the desired file number
test_file.show_traces(plot_variables=['intensity_total', 'intensity', 'FRET', 'classification_donor_active', 'classification_hmm', 'classification'],
                     ylims=[(0, 1000), (0, 1000), (0, 1),  (-0.5, 1.5),  (-2.5, 1.5), (-2.5, 1.5)],
                     colours=[('k'), ('green', 'red'), ('blue'), ('k'), ('k'), ('k')])

test_file.show_traces(plot_variables=['intensity', 'FRET', 'classification_donor_active', 'classification_hmm', 'classification'],
                     ylims=[(0, 1000), (0, 1),  (-0.5, 1.5),  (-2.5, 1.5), (-2.5, 1.5)],
                     colours=[('green', 'red'), ('blue'), ('k'), ('k'), ('k')])

##### plot FRET histogram and intensity vs FRET correlation

test_file.FRET.plot.hist(bins=100, range=(0,1.5), ylim=(0,10000));plt.xlabel("FRET"); plt.ylabel("Count"); plt.title("FRET Histogram"); plt.show()

plt.scatter(test_file.FRET, test_file.intensity_total, s=5, alpha=0.5)
plt.xlabel("FRET")
plt.ylabel("Intensity (a.u.)")
plt.title("Intensity vs FRET")
plt.xlim(0, 1.2)
plt.ylim(0, 2000)
plt.show()

##### plot FRET histogram and intensity vs FRET correlation FOR Selected molecules only

test_file.FRET[test_file.selected].plot.hist(bins=100, range=(0,1.5)); plt.ylim(0,10000); plt.xlabel("FRET"); plt.ylabel("Count"); plt.title("FRET Histogram (Selected Molecules)"); plt.show()

plt.scatter(
    test_file.FRET[test_file.selected],
    test_file.intensity_total[test_file.selected],
    s=5, alpha=0.5
)
plt.xlabel("FRET")
plt.ylabel("Intensity (a.u.)")
plt.title("Intensity vs FRET (Selected Molecules)")
plt.xlim(0, 1.2)
plt.ylim(0, 2000)
plt.show()

#For all files in file selection

file_selection = exp.files[1:22]

for file in file_selection:
    intensity_total_maximum_threshold = 1500
    intensity_total_rolling = file.intensity_total.rolling(frame=8, center=True).mean().dropna('frame')
    selection = (intensity_total_rolling < intensity_total_maximum_threshold).all(dim='frame')
    file.set_variable(selection, name='selection_intensity_total')

    intensity_red_threshold_minimum = 100
    intensity_red_intensity_rolling = (file.intensity.sel(channel=1, drop=True).rolling(frame=3, center=True).mean().dropna('frame'))
    selection = (intensity_red_intensity_rolling> intensity_red_threshold_minimum).any('frame')
    file.set_variable(selection, name='selection_intensity_red_min')
    file.apply_selections(['selection_intensity_total','selection_intensity_red_min'])

### Trace classification
window_size = 11
intensity_total_minimum = 200

for file in file_selection:
    classification = file.intensity_total > intensity_total_minimum
    classification = classification.astype(int).rolling(frame=window_size, center=True, min_periods=1).median().astype(bool)
    file.set_variable(classification, name='classification_donor_active', dims=('molecule','frame'))
    file.apply_classifications(classification_donor_active=-1)

### Hidden Markov modelling
def classification_function(test_file):
    file.classify_hmm(variable='FRET')

    file.apply_selections(['selection_intensity_total'])
    file.apply_classifications(classification_donor_active=-1, classification_hmm=[None, 0, 1])

### ### classification plot
test_file = file_selection[0]  # Change number to the desired file number
test_file.show_traces(plot_variables=['intensity_total', 'intensity', 'FRET', 'classification_donor_active', 'classification_hmm', 'classification'],
                     ylims=[(0, 1500), (0, 1500), (0, 1),  (-0.5, 1.5),  (-2.5, 1.5), (-2.5, 1.5)],
                     colours=[('k'), ('green', 'red'), ('blue'), ('k'), ('k'), ('k')])

#Dwell time analysis
test_file.determine_dwells_from_classification(variable='FRET', selected=False, inactivate_start_and_end_states=False)
test_file.analyze_dwells(method='histogram_fit', number_of_exponentials=[1,2])
fig, axes = plt.subplots(1,2, figsize=(9,3), layout='constrained')
_  = test_file.plot_dwell_analysis(plot_range=(0,2), axes=axes, log=False)
