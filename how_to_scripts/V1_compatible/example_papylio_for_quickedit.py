import papylio as pp
import numpy as np
import importlib
#importlib.reload(pp.file)


exp = pp.Experiment(r'C:\Users\jkerssemakers\OneDrive - Delft University of Technology\Documents\GitHub\Papylio example dataset_flat_v1')
exp.channels = ['donor', 'acceptor']
test_file=exp.files[1]
file_selection = exp.files.select('SSH')
#Set as single channel_green
if 0:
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