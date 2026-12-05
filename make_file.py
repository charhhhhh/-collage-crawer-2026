import os
from mun import *

os.chdir("C:/Program Files (x86)/code/collage-crawer/data/111-schools")
for i in school_mun_111:
    file = open(f"{i}.json", "w")
print("done!")
