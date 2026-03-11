from utils import REPOS_DIR, SAMPLE_SIZE, PRS_GROUPED_BY_MONTH_FILE
import os
import pandas as pd
from collections import defaultdict
from datetime import datetime


def group_by_month(attribute):
    all_attributes = {}
    with os.scandir(REPOS_DIR) as items:
        i = 0
        for item in items:
            if item.is_dir():
                folder = item.name
                owner, name = folder.split("_")

                i += 1
                print(f"[{i}/{SAMPLE_SIZE}] Processing repository: {owner}/{name}")

                path = os.path.join(REPOS_DIR, folder, folder + f"_{attribute}.xlsx")
                df = pd.read_excel(path)

                df['createdAt'] = pd.to_datetime(df['createdAt'])

                df = df[
                    ((df['createdAt'] >= '2018-03-01') & (df['createdAt'] < '2022-03-01')) |
                    ((df['createdAt'] >= '2023-03-01') & (df['createdAt'] < '2025-03-01'))
                ]

                df['MonthYear'] = df['createdAt'].dt.strftime('%m/%Y')

                groupByMonth = {mes: dados for mes, dados in df.groupby('MonthYear')}
                all_attributes[folder] = groupByMonth

    return all_attributes


def main():
    all_prs = group_by_month("issues")
    tables = []

    for key_folder, dict_months in all_prs.items():
        for month, df in dict_months.items():
            print(f"Processing: {key_folder} | Month: {month}")
            df = df.copy()
            df['Origin'] = key_folder
            tables.append(df)


    final_df = pd.concat(tables, ignore_index=True)
    final_df = final_df.sort_values(by=['Origin', 'createdAt'])
    final_df.to_excel(PRS_GROUPED_BY_MONTH_FILE, index=False)
    print("File 'prs_grouped_by_month.xlsx' succesfully created!")


if "__main__":
    main()