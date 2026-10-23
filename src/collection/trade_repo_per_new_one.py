import pandas as pd

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # raiz do repositorio, para importar src

from src.utils import FILTERED_BY_COMMITS_PRS_ISSUES_FILE, FILTERED_BY_SAMPLE_SIZE_FILE

repo = input('Which repository you want to eliminate? (format: owner_name)\nA: ')

sample = pd.read_excel(FILTERED_BY_SAMPLE_SIZE_FILE)
filtered = pd.read_excel(FILTERED_BY_COMMITS_PRS_ISSUES_FILE)

owner, name = repo.split('_')

sample_size = len(sample)

sample = sample.drop(sample[(sample["owner"] == owner) & (sample["name"] == name)].index)
print('Repository removed from sample!')

while True:
    random_row = filtered.sample(n=1)
    
    random_owner = random_row.iloc[0]["owner"]
    random_name = random_row.iloc[0]["name"]
    
    is_removed = (random_owner == owner) and (random_name == name)
    is_duplicate = ((sample["owner"] == random_owner) & (sample["name"] == random_name)).any()
    
    if not is_duplicate and not is_removed:
        print(f'New repository: {random_owner}/{random_name}')
        break

if len(sample) == sample_size - 1:
    sample = pd.concat([sample, random_row], ignore_index=True)
    sample = sample.sort_values(by=["owner", "name"], key=lambda col: col.str.lower())
    sample.to_excel(FILTERED_BY_SAMPLE_SIZE_FILE, index=False)
    print('Sample updated!')
else:
    print('Something went wrong')
