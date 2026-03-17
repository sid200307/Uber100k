import os
import gzip
import json
import threading
from config import DATA_DIR
files = os.listdir(DATA_DIR)
files.sort()
# start=0
# files = os.listdir(DATA_DIR)
# end=len(files)

def load_files(data_dir, start, end):
    
    for file in files[start:end]:
        path = os.path.join(data_dir, file)
        try:
            with gzip.open(path, "rt", encoding="utf-8",errors="replace") as f: #decompress
                yield json.load(f)

        except Exception as e:
            print("Error in func:", load_files.__name__, '\nError: ', e)



