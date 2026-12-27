from itertools import chain

import glob
import os
import re

if not os.path.exists("Makefile"):
    print("Please run this script from your root folder.")
    quit()

for inc_fname in chain(glob.glob("./data/scripts/*.inc"), glob.glob("./data/maps/*/scripts.inc")):
    new_lines = []
    with open(inc_fname, "r") as inc_fp:
        lines = inc_fp.readlines()
        for line in lines:
            line = re.sub(r'(\W)MALE', r'\g<1>TRAINER_GENDER_MALE', line)
            line = re.sub(r'(\W)FEMALE', r'\g<1>TRAINER_GENDER_FEMALE', line)
            new_lines.append(line)
    with open(inc_fname, 'w+') as file:
        for line in new_lines:
            file.write(line)
