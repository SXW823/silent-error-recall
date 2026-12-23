import glob
def read_gaussian_outputfiles():
    list_of_files = []
    for file in glob.glob("*.out"):
        list_of_files.append(file)
    list_of_files.sort()
    return list_of_files
