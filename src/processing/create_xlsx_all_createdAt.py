import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # raiz do repositorio, para importar src

from src.utils import REPOS_DIR, SAMPLE_SIZE, PRS_CREATEDAT_GROUPED_BY_MONTH_FILE, ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE
import os
import pandas as pd
from collections import defaultdict
from datetime import datetime


def group_by_month_createdAt():
    all_prs = {}
    all_issues = {}
    with os.scandir(REPOS_DIR) as items:
        i = 0
        for item in items:
            if item.is_dir():
                folder = item.name
                owner, name = folder.split("_")

                i += 1
                print(f"[{i}/{SAMPLE_SIZE}] Processing repository: {owner}/{name}")

                prs_path = os.path.join(REPOS_DIR, folder, folder + f"_prs.xlsx")
                issues_path = os.path.join(REPOS_DIR, folder, folder + "_issues.xlsx")

                prs_df = pd.read_excel(prs_path)                
                issues_df = pd.read_excel(issues_path)

                prs_df['createdAt'] = pd.to_datetime(prs_df['createdAt'])
                issues_df['createdAt'] = pd.to_datetime(issues_df['createdAt'])

                prs_df = prs_df[
                    ((prs_df['createdAt'] >= '2018-03-01') & (prs_df['createdAt'] < '2022-03-01')) |
                    ((prs_df['createdAt'] >= '2023-03-01') & (prs_df['createdAt'] < '2025-03-01'))
                ]
                issues_df = issues_df[
                    ((issues_df['createdAt'] >= '2018-03-01') & (issues_df['createdAt'] < '2022-03-01')) |
                    ((issues_df['createdAt'] >= '2023-03-01') & (issues_df['createdAt'] < '2025-03-01'))
                ]

                prs_df['MonthYear'] = prs_df['createdAt'].dt.strftime('%m/%Y')
                issues_df['MonthYear'] = issues_df['createdAt'].dt.strftime('%m/%Y')

                prs_groupByMonth = {month: data for month, data in prs_df.groupby('MonthYear')}
                issues_groupByMonth = {month: data for month, data in issues_df.groupby('MonthYear')}

                all_prs[folder] = prs_groupByMonth
                all_issues[folder] = issues_groupByMonth

    return all_prs, all_issues


def main():
    all_prs, all_issues = group_by_month_createdAt()
    tables = []

    print("Creating all PULL REQUESTS excel...")
    for key_folder, dict_months in all_prs.items():
        for month, prs_df in dict_months.items():
            print(f"[prs] Processing: {key_folder} | Month: {month}")
            prs_df = prs_df.copy()
            prs_df['Origin'] = key_folder
            tables.append(prs_df)

    final_prs_df = pd.concat(tables, ignore_index=True)
    final_prs_df = final_prs_df.sort_values(by=['Origin', 'createdAt'])
    final_prs_df.to_excel(PRS_CREATEDAT_GROUPED_BY_MONTH_FILE, index=False)

    print(f"File 'prs_grouped_by_month.xlsx' succesfully created!")

    print("Creating all ISSUES excel...")
    tables = []
    for key_folder, dict_months in all_issues.items():
        for month, df in dict_months.items():
            print(f"[issues] Processing: {key_folder} | Month: {month}")
            df = df.copy()
            df['Origin'] = key_folder
            tables.append(df)

    final_issues_df = pd.concat(tables, ignore_index=True)
    final_issues_df = final_issues_df.sort_values(by=['Origin', 'createdAt'])
    final_issues_df.to_excel(ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE, index=False)

    print(f"File 'issues_grouped_by_month.xlsx' succesfully created!")
    

if __name__ == "__main__":
    main()
