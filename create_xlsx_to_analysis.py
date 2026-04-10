import os
import pandas as pd
import json

from utils import (
    REPOS_DIR, SAMPLE_SIZE,
    ALL_NEW_AUTHORS_PER_PERIOD_FILE,
    ALL_PRS_CREATEDAT_PER_PERIOD_FILE,
    ALL_PRS_MERGEDAT_PER_PERIOD_FILE,
    ALL_ISSUES_CREATEDAT_PER_PERIOD_FILE,
    ALL_ISSUES_BUG_PER_PERIOD_FILE
)

all_new_authors = []
all_issues_createdAt = []
all_issues_bug = []
all_prs_createdAt = []
all_prs_mergedAt = []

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

            with open(os.path.join(REPOS_DIR, folder, folder + f"_prs_issues.json")) as prs_issues_path:
                prs_issues_data = json.load(prs_issues_path)

            metrics_period = prs_issues_data.get("metrics_per_period", {})

            all_issues_createdAt.append({
                "Repository": folder,
                "03/2018-02/2020": metrics_period.get("03/2018-02/2020", {}).get("issues_createdAt", 0),
                "03/2020-02/2022": metrics_period.get("03/2020-02/2022", {}).get("issues_createdAt", 0),
                "03/2023-02/2025": metrics_period.get("03/2023-02/2025", {}).get("issues_createdAt", 0)
            })

            all_issues_bug.append({
                "Repository": folder,
                "03/2018-02/2020": metrics_period.get("03/2018-02/2020", {}).get("issues_bug", 0),
                "03/2020-02/2022": metrics_period.get("03/2020-02/2022", {}).get("issues_bug", 0),
                "03/2023-02/2025": metrics_period.get("03/2023-02/2025", {}).get("issues_bug", 0)
            })

            all_prs_createdAt.append({
                "Repository": folder,
                "03/2018-02/2020": metrics_period.get("03/2018-02/2020", {}).get("prs_createdAt", 0),
                "03/2020-02/2022": metrics_period.get("03/2020-02/2022", {}).get("prs_createdAt", 0),
                "03/2023-02/2025": metrics_period.get("03/2023-02/2025", {}).get("prs_createdAt", 0)
            })

            all_prs_mergedAt.append({
                "Repository": folder,
                "03/2018-02/2020": metrics_period.get("03/2018-02/2020", {}).get("prs_mergedAt", 0),
                "03/2020-02/2022": metrics_period.get("03/2020-02/2022", {}).get("prs_mergedAt", 0),
                "03/2023-02/2025": metrics_period.get("03/2023-02/2025", {}).get("prs_mergedAt", 0)
            })

            periods = data.get("new_authors_per_period", {})
            
            repo_record = {
                "Repository": folder,
                "03/2018-02/2020": periods.get("03/2018-02/2020", 0),
                "03/2020-02/2022": periods.get("03/2020-02/2022", 0),
                "03/2023-02/2025": periods.get("03/2023-02/2025", 0)
            }
            
            all_new_authors.append(repo_record)

    pd.DataFrame(all_new_authors).to_excel(ALL_NEW_AUTHORS_PER_PERIOD_FILE, index=False)
    pd.DataFrame(all_issues_createdAt).to_excel(ALL_ISSUES_CREATEDAT_PER_PERIOD_FILE, index=False)
    pd.DataFrame(all_issues_bug).to_excel(ALL_ISSUES_BUG_PER_PERIOD_FILE, index=False)
    pd.DataFrame(all_prs_createdAt).to_excel(ALL_PRS_CREATEDAT_PER_PERIOD_FILE, index=False)
    pd.DataFrame(all_prs_mergedAt).to_excel(ALL_PRS_MERGEDAT_PER_PERIOD_FILE, index=False)