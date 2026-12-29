"""
Purpose:
    Basic example of a Papylio analysis workflow.

Papylio version:
    V0

Type:
    General example of basic setup

Notes:
    Adapt the experiment path and file selection before running.
"""



import papylio as pp
import numpy as np
import importlib
mainPath = r'C:\anypath'
exp = pp.Experiment(mainPath)

test_file=exp.files[1]
file_selection = exp.files.select('image_')
#Set as single channel_green
for file in file_selection:
    file.movie.channels = [file.movie.channels[0]]
    file.movie.channel_arrangement = np.array([[[0]]])
exp.print_files()



test_file.find_coordinates()
#test_file.show_coordinates_in_image(vmax=500)
#test_file.extract_traces()

print('done')
#
#
#
# #test_file.export_traces_text_file_single_column(0, 5,40)
#
# print('done')