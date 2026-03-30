import os
import pandas as pd
import json

from utils import REPOS_DIR, SAMPLE_SIZE, ALL_NEW_AUTHORS_PER_PERIOD_FILE, ALL_NEW_AUTHORS_PER_MONTH_FILE

all_repos = []
all_repos_months = []

with os.scandir(REPOS_DIR) as items:
    i = 0
    for item in items:
        if item.is_dir():
            folder = item.name
            owner, name = folder.split("_")

            i += 1
            print(f"[{i}/{SAMPLE_SIZE}] Processing repository: {owner}/{name}")

            with open(os.path.join(REPOS_DIR, folder, folder + f"_commits_data.json")) as commits_path:
                data = json.load(commits_path)
            
            periods = data.get("new_authors_per_period", {})
            
            repo_record = {
                "Repository": folder,
                "03/2018-02/2020": periods.get("03/2018-02/2020", 0),
                "03/2020-02/2022": periods.get("03/2020-02/2022", 0),
                "03/2023-02/2025": periods.get("03/2023-02/2025", 0)
            }
            
            all_repos.append(repo_record)

            months = data.get("new_authors_per_month", {})
            repo_month_record = {"Repository": folder}
            repo_month_record.update(months)
            all_repos_months.append(repo_month_record)

    repositories_table = pd.DataFrame(all_repos)
    repositories_table.to_excel(ALL_NEW_AUTHORS_PER_PERIOD_FILE, index=False)

    repositories_months_table = pd.DataFrame(all_repos_months)
    repositories_months_table.fillna(0, inplace=True)
    repositories_months_table.to_excel(ALL_NEW_AUTHORS_PER_MONTH_FILE, index=False)