import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # raiz do repositorio, para importar src

from src.utils import REPOS_DIR, SAMPLE_SIZE, PRS_MERGEDAT_GROUPED_BY_MONTH_FILE
import os
import pandas as pd
from collections import defaultdict
from datetime import datetime


def group_by_month():
    all_prs = {}
    with os.scandir(REPOS_DIR) as items:
        i = 0
        for item in items:
            if item.is_dir():
                folder = item.name
                owner, name = folder.split("_")

                i += 1
                print(f"[{i}/{SAMPLE_SIZE}] Processing repository: {owner}/{name}")

                prs_path = os.path.join(REPOS_DIR, folder, folder + f"_prs.xlsx")

                prs_df = pd.read_excel(prs_path)              

                prs_df['mergedAt'] = pd.to_datetime(prs_df['mergedAt'])

                prs_df = prs_df[
                    ((prs_df['mergedAt'] >= '2018-03-01') & (prs_df['mergedAt'] < '2022-03-01')) |
                    ((prs_df['mergedAt'] >= '2023-03-01') & (prs_df['mergedAt'] < '2025-03-01'))
                ]

                prs_df['MonthYear'] = prs_df['mergedAt'].dt.strftime('%m/%Y')

                prs_groupByMonth = {month: data for month, data in prs_df.groupby('MonthYear')}

                all_prs[folder] = prs_groupByMonth

    return all_prs


def main():
    all_prs = group_by_month()
    tables = []

    print("Creating all PULL REQUESTS MERGEDAT excel...")
    for key_folder, dict_months in all_prs.items():
        for month, prs_df in dict_months.items():
            print(f"[prs] Processing: {key_folder} | Month: {month}")
            prs_df = prs_df.copy()
            prs_df['Origin'] = key_folder
            tables.append(prs_df)

    final_prs_df = pd.concat(tables, ignore_index=True)
    final_prs_df = final_prs_df.sort_values(by=['Origin', 'mergedAt'])
    final_prs_df.to_excel(PRS_MERGEDAT_GROUPED_BY_MONTH_FILE, index=False)

    print(f"File 'prs_mergedAt_grouped_by_month.xlsx' succesfully created!")
    

if __name__ == "__main__":
    main()
