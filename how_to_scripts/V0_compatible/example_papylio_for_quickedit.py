import papylio as pp
import numpy as np
import importlib
#importlib.reload(pp.file)
    #Ivo HJ default mini version:
#exp = pp.Experiment(r'C:\Users\jkerssemakers\OneDrive - Delft University of Technology\Documents\GitHub\papylio_testdata_mini')
    #Ziming test, 20-10-26
#exp = pp.Experiment(r'C:\Users\jkerssemakers\OneDrive - Delft University of Technology\ChJ_Data_In\Ziming check\WZ20261019-Sigmacote-200ug mL BSA-biotin-Pluronic-Strep-ProG-333nM rituximab-125X 1a MM-100 350 100%\images\RAW_DATA')
    #Ziming test, 20-10-26
exp = pp.Experiment(r'C:\Users\jkerssemakers\OneDrive - Delft University of Technology\ChJ_Data_In\Ziming check\WZ20260930-Gasket-25X 2a-Sigmacote-PBST-Background-100 150 100%\images\RAW_DATA')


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