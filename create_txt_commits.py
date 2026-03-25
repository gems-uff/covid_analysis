import os
import pandas as pd

from utils import SAMPLE_SIZE, REPOS_DIR

def process_repo_commits():
    period_1 = pd.period_range(start='2018-03', end='2022-02', freq='M')
    period_2 = pd.period_range(start='2023-03', end='2025-02', freq='M')
    all_periods = period_1.union(period_2)

    with os.scandir(REPOS_DIR) as items:
        i = 0
        for item in items:
            if item.is_dir():
                folder = item.name
                i += 1
                print(f"[{i}/{SAMPLE_SIZE}] Processing: {folder}")

                excel_path = os.path.join(REPOS_DIR, folder, folder + "_commits.xlsx")
                txt_path = os.path.join(REPOS_DIR, folder, folder + "_commits_data.txt")

                if not os.path.exists(excel_path):
                    print(f"File not found: {excel_path}")
                    continue

                df = pd.read_excel(excel_path)

                df["commit_date"] = pd.to_datetime(df["commit_date"])

                total_authors = df['author_email'].nunique()

                first_appearance = df.groupby('author_email')["commit_date"].min().reset_index()

                valid_period = (
                    ((first_appearance["commit_date"] >= '2018-03-01') & (first_appearance["commit_date"] < '2022-03-01')) |
                    ((first_appearance["commit_date"] >= '2023-03-01') & (first_appearance["commit_date"] < '2025-03-01'))
                )

                filtered_authors = first_appearance[valid_period].copy()
                filtered_authors['period_sort'] = filtered_authors["commit_date"].dt.to_period('M')

                monthly_counts = filtered_authors.groupby('period_sort').size()
                
                monthly_counts = monthly_counts.reindex(all_periods, fill_value=0)

                with open(txt_path, 'w', encoding='utf-8') as f:
                    f.write(f"{total_authors}\n")
                    for period, count in monthly_counts.items():
                        f.write(f"{period.strftime('%m/%Y')}: {count}\n")

def main():
    print("Starting commit analysis...")
    process_repo_commits()
    print("Finished creating all text files!")

if __name__ == "__main__":
    main()