import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from utils import PRS_GROUPED_BY_MONTH_FILE, ISSUES_GROUPED_BY_MONTH_FILE, BOXPLOT_PRS_PER_MONTH_FILE, BOXPLOT_ISSUES_PER_MONTH_FILE

def generate_boxplot_from_excel():
    print('Reading excels...')
    prs_df = pd.read_excel(PRS_GROUPED_BY_MONTH_FILE)
    issues_df = pd.read_excel(ISSUES_GROUPED_BY_MONTH_FILE)

    counts_prs_df = prs_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='PR_Count')
    counts_issues_df = issues_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='PR_Count')

    counts_prs_df['SortDate'] = pd.to_datetime(counts_prs_df['MonthYear'], format='%m/%Y')
    counts_issues_df['SortDate'] = pd.to_datetime(counts_issues_df['MonthYear'], format='%m/%Y')

    counts_prs_df = counts_prs_df.sort_values('SortDate')
    counts_issues_df = counts_issues_df.sort_values('SortDate')

    issues_ordered_months = counts_issues_df['MonthYear'].unique().tolist()
    prs_ordered_months = counts_prs_df['MonthYear'].unique().tolist()

    # PULL REQUESTS
    print('Creating PULL REQUESTS bloxplot...')
    plt.figure(figsize=(16, 8))

    sns.boxplot(
        data=counts_prs_df,
        x='MonthYear',
        y='PR_Count',
        order=counts_prs_df['MonthYear'].unique()
    )

    if '02/2020' in prs_ordered_months:
        idx_1 = prs_ordered_months.index('02/2020')
        plt.axvline(x=idx_1 + 0.5, color='red', linestyle='--', linewidth=2)

    if '02/2022' in prs_ordered_months:
        idx_2 = prs_ordered_months.index('02/2022')
        plt.axvline(x=idx_2 + 0.5, color='red', linestyle='--', linewidth=2)

    plt.xticks(rotation=90)
    plt.tight_layout()

    print('Saving PULL REQUESTS boxplot...')
    plt.savefig(BOXPLOT_PRS_PER_MONTH_FILE)
    print('PULL REQUESTS boxplot succesfully created!')
    plt.close()

    #ISSUES
    print('Creating ISSUES bloxplot...')
    plt.figure(figsize=(16, 8))

    sns.boxplot(
        data=counts_issues_df,
        x='MonthYear',
        y='PR_Count',
        order=counts_issues_df['MonthYear'].unique()
    )

    if '02/2020' in issues_ordered_months:
        idx_1 = issues_ordered_months.index('02/2020')
        plt.axvline(x=idx_1 + 0.5, color='red', linestyle='--', linewidth=2)

    if '02/2022' in issues_ordered_months:
        idx_2 = issues_ordered_months.index('02/2022')
        plt.axvline(x=idx_2 + 0.5, color='red', linestyle='--', linewidth=2)

    plt.xticks(rotation=90)
    plt.tight_layout()

    print('Saving ISSUES boxplot...')
    plt.savefig(BOXPLOT_ISSUES_PER_MONTH_FILE)
    print('ISSUES boxplot succesfully created!')
    plt.close()


def main():
    generate_boxplot_from_excel()


if __name__ == "__main__":
    main()