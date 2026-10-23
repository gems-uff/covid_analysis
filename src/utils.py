import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
RESOURCES_DIR = BASE_DIR + os.sep + 'resources'
REPOS_DIR = RESOURCES_DIR + os.sep + 'repos'
PLOTS_DIR = RESOURCES_DIR + os.sep + 'plots'
COLLECTION_DIR = RESOURCES_DIR + os.sep + 'collection'
PROCESSING_DIR = RESOURCES_DIR + os.sep + 'processing'
BOTS_DIR = RESOURCES_DIR + os.sep + 'bots'

# Cria as pastas de resources caso ainda nao existam (por exemplo, apos clonar o repositorio)
for directory in (REPOS_DIR, PLOTS_DIR, COLLECTION_DIR, PROCESSING_DIR, BOTS_DIR):
    os.makedirs(directory, exist_ok=True)

TEST_FILE = COLLECTION_DIR + os.sep + 'test_projects.xlsx'
PROJECTS_FILE = COLLECTION_DIR + os.sep + 'all_projects.xlsx'
FILTERED_BY_COMMITS_PRS_ISSUES_FILE = COLLECTION_DIR + os.sep + 'filtered_by_commits_prs_issues.xlsx'
FILTERED_BY_SAMPLE_SIZE_FILE = COLLECTION_DIR + os.sep + 'filtered_by_sample_size.xlsx'
FILTERED_BY_AUTHORS_FILE = COLLECTION_DIR + os.sep + 'filtered_by_authors.xlsx'
PRS_CREATEDAT_GROUPED_BY_MONTH_FILE = PROCESSING_DIR + os.sep + 'prs_createdAt_grouped_by_month.xlsx'
PRS_MERGEDAT_GROUPED_BY_MONTH_FILE = PROCESSING_DIR + os.sep + 'prs_mergedAt_grouped_by_month.xlsx'
ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE = PROCESSING_DIR + os.sep + 'issues_createdAt_grouped_by_month.xlsx'
ISSUES_BUG_GROUPED_BY_MONTH_FILE = PROCESSING_DIR + os.sep + 'issues_bug_grouped_by_month.xlsx'

SUCCESSFUL_CLONES_FILE = COLLECTION_DIR + os.sep + 'successful_clones.txt'
SUCCESSFUL_PRS_FILE = COLLECTION_DIR + os.sep + 'successful_prs.txt'
SUCCESSFUL_ISSUES_FILE = COLLECTION_DIR + os.sep + 'successful_issues.txt'
SUCCESSFUL_COMMITS_FILE = COLLECTION_DIR + os.sep + 'successful_commits.txt'

BOT_CANDIDATES_FILE = BOTS_DIR + os.sep + 'bot_candidates.txt'
AUTHOR_TYPES_FILE = BOTS_DIR + os.sep + 'author_types.txt'
BOT_VALIDATION_SAMPLE_FILE = BOTS_DIR + os.sep + 'bot_validation_sample.xlsx'
BOT_VALIDATION_LABELS_FILE = BOTS_DIR + os.sep + 'bot_validation_labels.xlsx'
BOT_VALIDATION_RESULTS_FILE = BOTS_DIR + os.sep + 'bot_validation_results.xlsx'
BOTS_PER_PERIOD_FILE = BOTS_DIR + os.sep + 'bots_per_period.xlsx'

ALL_NEW_AUTHORS_PER_PERIOD_FILE = PROCESSING_DIR + os.sep + 'all_new_authors_per_period.xlsx'
ALL_NEW_AUTHORS_PER_MONTH_FILE = PROCESSING_DIR + os.sep + 'all_new_authors_per_month.xlsx'
ALL_PRS_CREATEDAT_PER_PERIOD_FILE = PROCESSING_DIR + os.sep + 'all_prs_createdAt_per_period.xlsx'
ALL_PRS_CREATEDAT_PER_MONTH_FILE = PROCESSING_DIR + os.sep + 'all_prs_createdAt_per_month.xlsx'
ALL_PRS_MERGEDAT_PER_PERIOD_FILE = PROCESSING_DIR + os.sep + 'all_prs_mergedAt_per_period.xlsx'
ALL_PRS_MERGEDAT_PER_MONTH_FILE = PROCESSING_DIR + os.sep + 'all_prs_mergedAt_per_month.xlsx'
ALL_ISSUES_CREATEDAT_PER_PERIOD_FILE = PROCESSING_DIR + os.sep + 'all_issues_createdAt_per_period.xlsx'
ALL_ISSUES_CREATEDAT_PER_MONTH_FILE = PROCESSING_DIR + os.sep + 'all_issues_createdAt_per_month.xlsx'
ALL_ISSUES_BUG_PER_PERIOD_FILE = PROCESSING_DIR + os.sep + 'all_issues_bug_per_period.xlsx'
ALL_ISSUES_BUG_PER_MONTH_FILE = PROCESSING_DIR + os.sep + 'all_issues_bug_per_month.xlsx'
ALL_ISSUES_BUG_PER_CREATEDAT_PER_PERIOD_FILE = PROCESSING_DIR + os.sep + 'all_issues_bug_per_createdAt_per_period.xlsx'
ALL_PRS_MERGEDAT_PER_CREATEDAT_PER_PERIOD_FILE = PROCESSING_DIR + os.sep + 'all_prs_mergedAt_per_createdAt_per_period.xlsx'

BOXPLOT_PRS_CREATEDAT_PER_MONTH_FILE = PLOTS_DIR + os.sep + 'boxplot_prs_createdAt_per_month.png'
BOXPLOT_PRS_MERGEDAT_PER_MONTH_FILE = PLOTS_DIR + os.sep + 'boxplot_prs_mergedAt_per_month.png'
BOXPLOT_ISSUES_CREATEDAT_PER_MONTH_FILE = PLOTS_DIR + os.sep + 'boxplot_issues_createdAt_per_month.png'
BOXPLOT_ISSUES_BUG_PER_MONTH_FILE = PLOTS_DIR + os.sep + 'boxplot_issues_bug_per_month.png'
BOXPLOT_NEW_AUTHORS_PER_MONTH_FILE = PLOTS_DIR + os.sep + 'boxplot_new_authors_per_month.png'
BOXPLOT_PRS_CREATEDAT_PER_PERIOD_FILE = PLOTS_DIR + os.sep + 'boxplot_prs_createdAt_per_period.png'
BOXPLOT_PRS_MERGEDAT_PER_PERIOD_FILE = PLOTS_DIR + os.sep + 'boxplot_prs_mergedAt_per_period.png'
BOXPLOT_ISSUES_CREATEDAT_PER_PERIOD_FILE = PLOTS_DIR + os.sep + 'boxplot_issues_createdAt_per_period.png'
BOXPLOT_ISSUES_BUG_PER_PERIOD_FILE = PLOTS_DIR + os.sep + 'boxplot_issues_bug_per_period.png'
BOXPLOT_NEW_AUTHORS_PER_PERIOD_FILE = PLOTS_DIR + os.sep + 'boxplot_new_authors_per_period.png'
BOXPLOT_ISSUES_BUG_PER_CREATEDAT_PER_PERIOD_FILE = PLOTS_DIR + os.sep + 'boxplot_issues_bug_per_createdAt_per_period.png'
BOXPLOT_PRS_MERGEDAT_PER_CREATEDAT_PER_PERIOD_FILE = PLOTS_DIR + os.sep + 'boxplot_prs_mergedAt_per_createdAt_per_period.png'

LINEPLOT_PRS_CREATEDAT_PER_MONTH_FILE = PLOTS_DIR + os.sep + 'lineplot_prs_createdAt_per_month.png'
LINEPLOT_PRS_MERGEDAT_PER_MONTH_FILE = PLOTS_DIR + os.sep + 'lineplot_prs_mergedAt_per_month.png'
LINEPLOT_ISSUES_CREATEDAT_PER_MONTH_FILE = PLOTS_DIR + os.sep + 'lineplot_issues_createdAt_per_month.png'
LINEPLOT_ISSUES_BUG_PER_MONTH_FILE = PLOTS_DIR + os.sep + 'lineplot_issues_bug_per_month.png'
LINEPLOT_NEW_AUTHORS_PER_MONTH_FILE = PLOTS_DIR + os.sep + 'lineplot_new_authors_per_month.png'
LINEPLOT_ISSUES_COMPARISON_PER_MONTH_FILE = PLOTS_DIR + os.sep + 'lineplot_issues_comparison_per_month.png'

GITHUB_URL = 'https://github.com'
GITHUB_GRAPHQL_URL = 'https://api.github.com/graphql'
GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')

SAMPLE_SIZE = 64

def load(file_path):
    repos = dict()
    print(f'Loading repositories from {file_path}...', end=' ')
    try:
        df = pd.read_excel(file_path, keep_default_na=False)
        for i, row in df.iterrows():
            repo = row.to_dict()
            repos[f'{repo['owner']}/{repo['name']}'] = repo
        print('Done!')
    except IOError:
        print('File not found! Starting with empty dataset.')
    return repos


def save(repos, file_path, columns=["createdAt", "pushedAt"]):
    print(f'Saving repositories to {file_path}...', end=' ')
    df = pd.DataFrame(repos.values())
    for col in columns:
        df[col] = (
            pd.to_datetime(df[col], errors="coerce", utc=True)
            .dt.tz_convert(None)
        )

    df.sort_values('stargazers', ascending=False, inplace=True)
    df.to_excel(file_path, index=False)
    print('Done!')