#%% cell 1: setup
#JK: a bit of administration
# #-------------------------------------------
# set up autoreload on all files
#%load_ext autoreload
#%autoreload 2
import sys
import os
# Build path to utils/
module_dir = os.path.abspath(os.path.join("..", "papylio_kers"))
print(module_dir)
# Add to sys.path
if module_dir not in sys.path:
    sys.path.append(module_dir)
#------------------------------------

# Import & settings
import numpy as np
from matplotlib import pyplot as plt
import matplotlib as mpl
import tqdm
import xarray as xr
import sys
from pathlib import Path
import random
# sys.path.append(str(Path(__file__).parents[1]))
import papylio as ta

from papylio.experiment import Experiment
from papylio.file import File
# from papylio.molecule import Molecule
from papylio.movie.movie import Movie
import joblib
from scipy.optimize import minimize
from scipy.optimize import curve_fit
mpl.use('Qt5Agg')
mpl.rcParams['pdf.fonttype'] = 42

if not 'experiment_path' in locals():
    experiment_path = Path.cwd().parent

#%% cell 2: use gui (err):---------------------------------
#from papylio.gui.start import start_gui
#start_gui()

#%% cell 3: Experiment import
#mainPath = r'D:\02 KyungLim_D\250909'
mainPath = r'C:\Users\jkerssemakers\OneDrive - Delft University of Technology\ChJ_recent\Papylio example dataset'
#load experiment:
exp = ta.Experiment(mainPath)
#print all the files:
exp.print_files()
#info testdata:
#0 = bead slide
#groups are 1-6, 7-12, 13-18
#choose and print a selection:
file_selection = exp.files[1:]  #all files
file_selection.print()

#%% cell 4: Perform mapping
mapping_file = exp.files[0]
mapping_file.perform_mapping()
figure, axis = mapping_file.show_image()
mapping_file.mapping.show(axis=axis, show_source=True)
plt.show()

#%% cell 5 Perform image corrections
plt.close('all')
file_selection.movie.determine_temporal_background_correction(method='median')
file_selection.movie.determine_spatial_background_correction()
file_selection.movie.show_correction('spatial_background_correction')
plt.show()
#%% cell 6 end marker
plt.close('all')
#jk-projected on ori names:
MT12L = file_selection[1:6]
MT24L = file_selection[7:13]
file_selection[0].show_average_image()

#%% cell 7 try one for checking
plt.close('all')
# Change the config file
# MT12L, MT24L: donor by channel average 1-300 / auto differnece 0.3
MT12L[0].find_coordinates()
MT12L[0].show_coordinates_in_image(vmax=200)
plt.show()

#%% cell 8 now,
if 0:  #do whole group
    MT12L.find_coordinates()
    MT12L.extract_traces()
else: # no time for that
    MT12L[3:4].find_coordinates()
    MT12L[3:4].extract_traces()
#show results:
MT12L[3:4].show_traces(plot_variables=['intensity', 'FRET'], ylims=[(0, 2000), (-0.5, 1.5)], colours=[('g', 'r'), 'b'])
plt.show()

#%% cell 9 : check the intensity plot
plt.close('all')
MT12L[3:4].intensity.sel(channel=0, frame=np.arange(20)).mean(dim='frame').plot.hist(bins=100, label='donor', color='green')
MT12L[3:4].intensity.sel(channel=0, frame=np.arange(20)).mean(dim='frame').plot.hist(bins=100, label='donor', color='green')
plt.show()
# #Plot intensity histogram _ one file
# file_selection[0].intensity_total.sel(frame=np.arange(20)).mean(dim='frame').plot.hist(bins=100, label='total')
# file_selection[0].intensity.sel(channel=0, frame=np.arange(20)).mean(dim='frame').plot.hist(bins=100, label='donor', color = 'green')
# file_selection[0].intensity.sel(channel=1, frame=np.arange(20)).mean(dim='frame').plot.hist(bins=100, label='acceptor', color = 'red')
#
# plt.legend()
# plt.ylim(0,150)
# plt.xlabel('Intensity (a.u.)')
# plt.ylabel('Counts (frames)')
# plt.title(file_selection[0])


#%% cell 10 : single donor
plt.close('all')
MT12L_Cy3 = MT12L[3:4]
intensity_total_maximum_threshold = 1500
for file in MT12L_Cy3:
    intensity_total_rolling = file.intensity_total.rolling(frame=5, center=True).mean().dropna('frame')
    selection_intensity_total_maximum = (intensity_total_rolling < intensity_total_maximum_threshold).all('frame')
    file.set_variable(selection_intensity_total_maximum, name='selection_intensity_total_maximum')
    file.apply_selections(['selection_intensity_total_maximum']) #Apply these selections to the dataset

#%% cell 11: example of selection criteria
if 0: # red check (ori was outcommented)
    intensity_red_threshold_minimum = 150
    intensity_red_intensity_rolling = (file.intensity.sel(channel=1, drop=True).rolling(frame=3, center=True).mean().dropna('frame'))
    selection = (intensity_red_intensity_rolling > intensity_red_threshold_minimum).any('frame')
    file.set_variable(selection, name='selection_intensity_red_min')
    file.apply_selections(['selection_intensity_total_maximum', 'selection_intensity_red_min'])
if 1:
    intensity_red_threshold_maximum = 2000
    intensity_red_intensity_rolling = (file.intensity.sel(channel=1, drop=True).rolling(frame=3, center=True).mean().dropna('frame'))
    selection = (intensity_red_intensity_rolling < intensity_red_threshold_maximum).all('frame')
    file.set_variable(selection, name='selection_intensity_red_max')
    #Apply these selections to the dataset
    file.apply_selections(['selection_intensity_total_maximum', 'selection_intensity_red_max'])

#%% cell 12: classification by HMM (default on FRET signal)
window_size = 11
file = MT12L_Cy3[0]
#photobleach of donor : -1 / min <, True = 0 (default), min >=, False = -1 (photobleach)
intensity_total_min = 150
classification = file.intensity_total > intensity_total_min
classification = classification.astype(int).rolling(frame=window_size, center=True, min_periods=1).median().astype(bool)
file.set_variable(classification, name='classification_donor_active', dims=('molecule','frame'))
file.apply_classifications(classification_donor_active=-1)
# file.apply_classifications(classification_donor_active=[-1,0],  classification_hmm=[None, 0, 1])

intensity_total_max = 1600
classification = file.intensity_total < intensity_total_max
classification = classification.astype(int).rolling(frame=window_size, center=True, min_periods=1).median().astype(bool)
file.set_variable(classification, name='classification_single_dye', dims=('molecule','frame'))
file.apply_classifications(classification_donor_active=-1, classification_single_dye=-2)

file.show_traces(plot_variables=['intensity_total', 'intensity', 'classification'] ,
                                  ylims=[(0, 3000), (0, 3000), (-3,2)],
                                  colours=[('k'), ('g', 'r'), ('purple',)]) #classification, classification_hmm

#%% cell 13: classification by HMM (workaround to apply hmm only to one channel: add the variable (intensity_green)
intensity_green = file.intensity.sel(channel=0, drop=True)
file.set_variable(intensity_green, name='intensity_green')
file.dataset #check the variable

#HMM
file.classify_hmm(variable='intensity_green') #instead of FRET variable
file.apply_selections(['selection_intensity_total_maximum', 'selection_intensity_red_max'])
file.apply_classifications(classification_donor_active=-1, classification_single_dye=-2,
                           classification_hmm=[None, 0, 1])

file.show_traces(plot_variables=['intensity_total', 'intensity', 'classification'] ,
                                  ylims=[(0, 3000), (0, 3000), (-3,2)],
                                  colours=[('k'), ('g', 'r'), ('purple',)]) #classification, classification_hmm

#%% cell 14: Transition rate
plt.close('all')
fig, ax = plt.subplots(figsize=(4,2))
rates_0_1 = file.dataset.sel(molecule=file.selected).transition_rate.sel(from_state=0, to_state=1)
label_0_1 = '$\\overline{k_{0\\rightarrow1}}$ = ' + \
            f'{rates_0_1.mean().item():.1f}±{rates_0_1.std().item():.1f} $s^{{-1}}$'
rates_0_1.plot.hist(bins=100, range=(0, 3), ax=ax, label=label_0_1, alpha=0.5)

fig, ax = plt.subplots(figsize=(4,2))
rates_1_0 = file.dataset.sel(molecule=file.selected).transition_rate.sel(from_state=1, to_state=0)
label_1_0 = '$\\overline{k_{1\\rightarrow0}}$ = ' + \
            f'{rates_1_0.mean().item():.1f}±{rates_1_0.std().item():.1f} $s^{{-1}}$'
rates_1_0.plot.hist(bins=100, range=(0, 3), ax=ax, label=label_1_0, alpha=0.5)


file.dataset #check the variable
file.determine_dwells_from_classification(variable='intensity_green', selected=True)
file.dwells
#maximum_likelihood_estimation, histogram_fit, cdf_fit
file.analyze_dwells(method='cdf_fit', number_of_exponentials=[1,2],
                    state_names={1: 'bound'},
                       plot=True, plot_dwell_analysis_kwargs={'plot_range':(0,15), 'plot_type': 'pdf'})

#%% cell 15: other
#Not using Ivo's function anymore -- switched to MLE
#files_of_interest[0].analyze_dwells(plot=True, state_names={0: 'Unbound state', 1: 'Bound state'}, logy=True , sharey=False)

# Get dwell times
files_of_interest[0].determine_dwells_from_classification(variable='FRET', selected=True)
files_of_interest[1].determine_dwells_from_classification(variable='FRET', selected=True)
files_of_interest[2].determine_dwells_from_classification(variable='FRET', selected=True)
