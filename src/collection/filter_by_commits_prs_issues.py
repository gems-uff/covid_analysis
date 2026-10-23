import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # raiz do repositorio, para importar src

from src.utils import PROJECTS_FILE, FILTERED_BY_COMMITS_PRS_ISSUES_FILE, REPOS_DIR
import pandas as pd
import os

def filter_by_commits_prs_issues(repos):
    filtered_repos = FILTERED_BY_COMMITS_PRS_ISSUES_FILE
    
    df = pd.read_excel(repos)

    commits = pd.to_numeric(df["commits"], errors="coerce")
    prs = pd.to_numeric(df["pullRequests"], errors="coerce")
    issues = pd.to_numeric(df["issues"], errors="coerce")

    mask = (commits >= 1000) & (prs >= 1000) & (issues >= 1000)
    filtered_df = df[mask].copy()

    for col in ["createdAt", "pushedAt"]:
        filtered_df[col] = (
            pd.to_datetime(filtered_df[col], errors="coerce", utc=True)
            .dt.tz_convert(None)
        )

    filtered_df = filtered_df.sort_values(by="commits")

    filtered_df.to_excel(filtered_repos, index=False)

    print(f"{len(df)-len(filtered_df)} projects removed from {repos} and saved {len(filtered_df)} to {filtered_repos}")


def main():
    os.makedirs(REPOS_DIR, exist_ok=True)

    filter_by_commits_prs_issues(PROJECTS_FILE)


if '__main__':
    main()
