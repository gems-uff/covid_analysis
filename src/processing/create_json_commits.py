import os
import json
import pandas as pd

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # raiz do repositorio, para importar src

from src.utils import SAMPLE_SIZE, REPOS_DIR, SUCCESSFUL_COMMITS_FILE


def get_custom_period(date):
    if pd.Timestamp('2018-03-01') <= date < pd.Timestamp('2020-03-01'):
        return '03/2018-02/2020'
    elif pd.Timestamp('2020-03-01') <= date < pd.Timestamp('2022-03-01'):
        return '03/2020-02/2022'
    elif pd.Timestamp('2023-03-01') <= date < pd.Timestamp('2025-03-01'):
        return '03/2023-02/2025'
    return 'invalid'


def process_repo_commits():
    period_1 = pd.period_range(start='2018-03', end='2022-02', freq='M')
    period_2 = pd.period_range(start='2023-03', end='2025-02', freq='M')
    all_periods = period_1.union(period_2)

    with os.scandir(REPOS_DIR) as items:
        i = 0

        with open(SUCCESSFUL_COMMITS_FILE, 'r') as file:
            processed = {line.strip() for line in file}

        for item in items:
            if item.is_dir():
                folder = item.name
                i += 1

                if folder in processed:
                    print(f'Skipped {folder}. Already processed!')
                    continue

                print(f"[{i}/{SAMPLE_SIZE}] Processing: {folder}")

                excel_path = os.path.join(REPOS_DIR, folder, folder + "_commits.xlsx")
                json_path = os.path.join(REPOS_DIR, folder, folder + "_commits_data.json")

                if not os.path.exists(excel_path):
                    print(f"File not found: {excel_path}")
                    continue

                df = pd.read_excel(excel_path)

                df["commit_date"] = pd.to_datetime(df["commit_date"])

                total_authors = int(df['author_email'].nunique())

                first_appearance = df.groupby('author_email')["commit_date"].min().reset_index()

                valid_period = (
                    ((first_appearance["commit_date"] >= '2018-03-01') & (first_appearance["commit_date"] < '2022-03-01')) |
                    ((first_appearance["commit_date"] >= '2023-03-01') & (first_appearance["commit_date"] < '2025-03-01'))
                )

                filtered_authors = first_appearance[valid_period].copy()

                # by period
                filtered_authors['period_sort'] = filtered_authors["commit_date"].apply(get_custom_period)
                period_counts = filtered_authors.groupby('period_sort').size()
                new_authors_per_period = {
                    period: int(count) 
                    for period, count in period_counts.items()
                }

                # by month
                filtered_authors['period_sort'] = filtered_authors["commit_date"].dt.to_period('M')
                monthly_counts = filtered_authors.groupby('period_sort').size()
                monthly_counts = monthly_counts.reindex(all_periods, fill_value=0)
                new_authors_per_month = {
                    period.strftime('%m/%Y'): int(count) 
                    for period, count in monthly_counts.items()
                }

                output_data = {
                    "total_authors": total_authors,
                    "new_authors_per_period": new_authors_per_period,
                    "new_authors_per_month": new_authors_per_month
                }

                with open(json_path, 'w', encoding='utf-8') as f:
                    json.dump(output_data, f, indent=4)

                with open(SUCCESSFUL_COMMITS_FILE, "a") as file:
                    file.write(f"{folder}\n")
                
def main():
    print("Starting commit analysis...")
    process_repo_commits()
    print("Finished creating all json files!")

if __name__ == "__main__":
    main()
