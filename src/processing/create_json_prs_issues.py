import os
import json
import pandas as pd

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # raiz do repositorio, para importar src

from src.utils import (
    REPOS_DIR, 
    ISSUES_BUG_GROUPED_BY_MONTH_FILE,
    ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE,
    PRS_CREATEDAT_GROUPED_BY_MONTH_FILE,
    PRS_MERGEDAT_GROUPED_BY_MONTH_FILE
)

period_1 = pd.period_range(start='2018-03', end='2022-02', freq='M')
period_2 = pd.period_range(start='2023-03', end='2025-02', freq='M')
valid_months = period_1.union(period_2).astype(str).tolist()

period_ranges = {
    "03/2018-02/2020": pd.period_range(start='2018-03', end='2020-02', freq='M').astype(str).tolist(),
    "03/2020-02/2022": pd.period_range(start='2020-03', end='2022-02', freq='M').astype(str).tolist(),
    "03/2023-02/2025": pd.period_range(start='2023-03', end='2025-02', freq='M').astype(str).tolist()
}

print('Reading issues bug excel...')
df_issues_bugs = pd.DataFrame()
if os.path.exists(ISSUES_BUG_GROUPED_BY_MONTH_FILE):
    df_issues_bugs = pd.read_excel(ISSUES_BUG_GROUPED_BY_MONTH_FILE)
    if 'createdAt' in df_issues_bugs.columns:
        df_issues_bugs['month'] = pd.to_datetime(df_issues_bugs['createdAt']).dt.to_period('M').astype(str)

print('Reading issues createdAt excel...')
df_issues_createdAt = pd.DataFrame()
if os.path.exists(ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE):
    df_issues_createdAt = pd.read_excel(ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE)
    if 'createdAt' in df_issues_createdAt.columns:
        df_issues_createdAt['month'] = pd.to_datetime(df_issues_createdAt['createdAt']).dt.to_period('M').astype(str)

print('Reading prs createdAt excel...')
df_prs_createdAt = pd.DataFrame()
if os.path.exists(PRS_CREATEDAT_GROUPED_BY_MONTH_FILE):
    df_prs_createdAt = pd.read_excel(PRS_CREATEDAT_GROUPED_BY_MONTH_FILE)
    if 'createdAt' in df_prs_createdAt.columns:
        df_prs_createdAt['month'] = pd.to_datetime(df_prs_createdAt['createdAt']).dt.to_period('M').astype(str)

print('Reading prs mergedAt excel...')
df_prs_mergedAt = pd.DataFrame()
if os.path.exists(PRS_MERGEDAT_GROUPED_BY_MONTH_FILE):
    df_prs_mergedAt = pd.read_excel(PRS_MERGEDAT_GROUPED_BY_MONTH_FILE)
    if 'mergedAt' in df_prs_mergedAt.columns:
        df_prs_mergedAt['month'] = pd.to_datetime(df_prs_mergedAt['mergedAt']).dt.to_period('M').astype(str)
    elif 'createdAt' in df_prs_mergedAt.columns:
        df_prs_mergedAt['month'] = pd.to_datetime(df_prs_mergedAt['createdAt']).dt.to_period('M').astype(str)

print('Processing repositories and creating JSON files...')
for repo_name in os.listdir(REPOS_DIR):
    repo_path = os.path.join(REPOS_DIR, repo_name)

    if not os.path.isdir(repo_path):
        continue
    
    metrics_by_month = {
        month: {"issues_createdAt": 0, "issues_bug": 0, "prs_createdAt": 0, "prs_mergedAt": 0} 
        for month in valid_months
    }

    if not df_issues_bugs.empty and 'Origin' in df_issues_bugs.columns:
        repo_specific_bugs = df_issues_bugs[df_issues_bugs['Origin'].astype(str).str.contains(repo_name, case=False, na=False)]
        repo_bug_counts = repo_specific_bugs.groupby('month').size()
        for month, count in repo_bug_counts.items():
            if month in metrics_by_month:
                metrics_by_month[month]["issues_bug"] += int(count)

    if not df_issues_createdAt.empty and 'Origin' in df_issues_createdAt.columns:
        repo_specific_issues = df_issues_createdAt[df_issues_createdAt['Origin'].astype(str).str.contains(repo_name, case=False, na=False)]
        repo_issues_counts = repo_specific_issues.groupby('month').size()
        for month, count in repo_issues_counts.items():
            if month in metrics_by_month:
                metrics_by_month[month]["issues_createdAt"] += int(count)

    if not df_prs_createdAt.empty and 'Origin' in df_prs_createdAt.columns:
        repo_specific_prs = df_prs_createdAt[df_prs_createdAt['Origin'].astype(str).str.contains(repo_name, case=False, na=False)]
        repo_prs_counts = repo_specific_prs.groupby('month').size()
        for month, count in repo_prs_counts.items():
            if month in metrics_by_month:
                metrics_by_month[month]["prs_createdAt"] += int(count)

    if not df_prs_mergedAt.empty and 'Origin' in df_prs_mergedAt.columns:
        repo_specific_merged = df_prs_mergedAt[df_prs_mergedAt['Origin'].astype(str).str.contains(repo_name, case=False, na=False)]
        repo_merged_counts = repo_specific_merged.groupby('month').size()
        for month, count in repo_merged_counts.items():
            if month in metrics_by_month:
                metrics_by_month[month]["prs_mergedAt"] += int(count)

    final_data = []
    for month in valid_months:
        record = {"month": month}
        record.update(metrics_by_month[month])
        final_data.append(record)

    aggregated_periods = {
        "03/2018-02/2020": {"issues_createdAt": 0, "issues_bug": 0, "prs_createdAt": 0, "prs_mergedAt": 0},
        "03/2020-02/2022": {"issues_createdAt": 0, "issues_bug": 0, "prs_createdAt": 0, "prs_mergedAt": 0},
        "03/2023-02/2025": {"issues_createdAt": 0, "issues_bug": 0, "prs_createdAt": 0, "prs_mergedAt": 0}
    }

    for period_name, months in period_ranges.items():
        for month in months:
            if month in metrics_by_month:
                aggregated_periods[period_name]["issues_createdAt"] += metrics_by_month[month]["issues_createdAt"]
                aggregated_periods[period_name]["issues_bug"] += metrics_by_month[month]["issues_bug"]
                aggregated_periods[period_name]["prs_createdAt"] += metrics_by_month[month]["prs_createdAt"]
                aggregated_periods[period_name]["prs_mergedAt"] += metrics_by_month[month]["prs_mergedAt"]

    final_data = {
        "metrics_per_period": aggregated_periods,
        "metrics_per_month": final_data
    }

    output_filename = f"{repo_name}_prs_issues.json"
    output_filepath = os.path.join(repo_path, output_filename)
    
    with open(output_filepath, 'w', encoding='utf-8') as f:
        json.dump(final_data, f, indent=4)
        print(f"Data successfully written to: {output_filepath}")

# for repo_name in os.listdir(REPOS_DIR):
#     repo_path = os.path.join(REPOS_DIR, repo_name)

#     if not os.path.isdir(repo_path):
#         continue

#     file = os.path.join(repo_path, repo_name + "_prs_issues.json")
#     if os.path.exists(file):
#         os.remove(file)
#         print(f"File deleted successfully: {file}")
#     else:
#         print(f"File not found: {file}")
