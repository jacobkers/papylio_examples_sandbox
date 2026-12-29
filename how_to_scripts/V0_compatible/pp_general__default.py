"""
Purpose:
    example of a Papylio analysis workflow.

Papylio version:
    V0

Type:
    User example: a more exploratory version, with successive changes to selections and settings.

Notes:
    Adapt the experiment path and file selection before running.
"""


import papylio as pp

# Experiment import
#exp = pp.Experiment()
mainPath = r'C:\anypath'
exp = pp.Experiment(mainPath)
exp.print_files()

test_file=exp.files[1]

# Emission channel mapping
mapping_file_index = 0
mapping_file = exp.files[mapping_file_index]

mapping_file.perform_mapping()

figure, axis = mapping_file.show_image()
mapping_file.mapping.show(axis=axis, show_source=True)


# File selection
file_selection = exp.files[2:5]  # Selection of files: change to the desired file range
file_selection = exp.files[1:2]  # Selection of files: change to the desired file range
file_selection = exp.files
# Background subtraction
file_selection.movie.determine_spatial_background_correction()


# Molecule localization - test on one file
test_file = file_selection[0]  # Change number to the desired file number
test_file.find_coordinates()
test_file.show_coordinates_in_image()


# Molecule localization - apply to all files
file_selection.find_coordinates()


# Trace extraction
file_selection.extract_traces()


# Show traces
test_file = file_selection[0]  # Change number to the desired file number
test_file.show_traces(plot_variables=['intensity', 'FRET'],
                     ylims=[(0, 35000), (0, 1)],
                     colours=[('green', 'red'), ('blue')])


#THEME: histograms-------------------------------------
#shows histogram of spot widths
test_file.determine_psf_size()

#2D plot of channels
test_file.histogram_2D_intensity_per_channel()

bins = [i * 0.01 for i in range(200)]
test_file.show_histogram('FRET', bins=bins)

#tips to self:
# -pass an axis to this hist function
#- check how to refresh
