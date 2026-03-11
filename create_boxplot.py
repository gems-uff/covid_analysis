import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from utils import PRS_CREATEDAT_GROUPED_BY_MONTH_FILE, PRS_MERGEDAT_GROUPED_BY_MONTH_FILE, ISSUES_GROUPED_BY_MONTH_FILE, BOXPLOT_PRS_CREATEDAT_PER_MONTH_FILE, BOXPLOT_PRS_MERGEDAT_PER_MONTH_FILE, BOXPLOT_ISSUES_PER_MONTH_FILE

def generate_boxplot_from_excel(showfliers_on):
    with_fliers = " (without flier).png"

    print('Reading excels...')
    prs_createdAt_df = pd.read_excel(PRS_CREATEDAT_GROUPED_BY_MONTH_FILE)
    prs_mergedAt_df = pd.read_excel(PRS_MERGEDAT_GROUPED_BY_MONTH_FILE)
    issues_df = pd.read_excel(ISSUES_GROUPED_BY_MONTH_FILE)

    counts_prs_createdAt_df = prs_createdAt_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')
    counts_prs_mergedAt_df = prs_mergedAt_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')
    counts_issues_df = issues_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')

    counts_prs_createdAt_df['SortDate'] = pd.to_datetime(counts_prs_createdAt_df['MonthYear'], format='%m/%Y')
    counts_prs_mergedAt_df['SortDate'] = pd.to_datetime(counts_prs_mergedAt_df['MonthYear'], format='%m/%Y')
    counts_issues_df['SortDate'] = pd.to_datetime(counts_issues_df['MonthYear'], format='%m/%Y')

    counts_prs_createdAt_df = counts_prs_createdAt_df.sort_values('SortDate')
    counts_prs_mergedAt_df = counts_prs_mergedAt_df.sort_values('SortDate')
    counts_issues_df = counts_issues_df.sort_values('SortDate')

    prs_createdAt_ordered_months = counts_prs_createdAt_df['MonthYear'].unique().tolist()
    prs_mergedAt_ordered_months = counts_prs_mergedAt_df['MonthYear'].unique().tolist()
    issues_ordered_months = counts_issues_df['MonthYear'].unique().tolist()

    # CREATED AT PULL REQUESTS
    print('Creating CREATED AT PULL REQUESTS bloxplot...')
    plt.figure(figsize=(16, 8))

    sns.boxplot(
        data=counts_prs_createdAt_df,
        x='MonthYear',
        y='Count',
        order=counts_prs_createdAt_df['MonthYear'].unique(),
        showfliers=showfliers_on
    )

    if '02/2020' in prs_createdAt_ordered_months:
        idx_1 = prs_createdAt_ordered_months.index('02/2020')
        plt.axvline(x=idx_1 + 0.5, color='red', linestyle='--', linewidth=2)

    if '02/2022' in prs_createdAt_ordered_months:
        idx_2 = prs_createdAt_ordered_months.index('02/2022')
        plt.axvline(x=idx_2 + 0.5, color='red', linestyle='--', linewidth=2)

    plt.xticks(rotation=90)
    plt.tight_layout()

    print('Saving CREATED AT PULL REQUESTS boxplot...')
    if showfliers_on:
        plt.savefig(BOXPLOT_PRS_CREATEDAT_PER_MONTH_FILE)
    else:
        plt.savefig(BOXPLOT_PRS_CREATEDAT_PER_MONTH_FILE[:-4] + with_fliers)
        
    print('CREATED AT PULL REQUESTS boxplot succesfully created!')
    plt.close()

    # MERGED AT PULL REQUESTS
    print('Creating MERGED AT PULL REQUESTS bloxplot...')
    plt.figure(figsize=(16, 8))

    sns.boxplot(
        data=counts_prs_mergedAt_df,
        x='MonthYear',
        y='Count',
        order=counts_prs_mergedAt_df['MonthYear'].unique(),
        showfliers=showfliers_on
    )

    if '02/2020' in prs_mergedAt_ordered_months:
        idx_1 = prs_mergedAt_ordered_months.index('02/2020')
        plt.axvline(x=idx_1 + 0.5, color='red', linestyle='--', linewidth=2)

    if '02/2022' in prs_mergedAt_ordered_months:
        idx_2 = prs_mergedAt_ordered_months.index('02/2022')
        plt.axvline(x=idx_2 + 0.5, color='red', linestyle='--', linewidth=2)

    plt.xticks(rotation=90)
    plt.tight_layout()

    print('Saving MERGED AT PULL REQUESTS boxplot...')
    if showfliers_on:
        plt.savefig(BOXPLOT_PRS_MERGEDAT_PER_MONTH_FILE)
    else:
        plt.savefig(BOXPLOT_PRS_MERGEDAT_PER_MONTH_FILE[:-4] + with_fliers)
        
    print('MERGED AT PULL REQUESTS boxplot succesfully created!')
    plt.close()

    #ISSUES
    print('Creating ISSUES bloxplot...')
    plt.figure(figsize=(16, 8))

    sns.boxplot(
        data=counts_issues_df,
        x='MonthYear',
        y='Count',
        order=counts_issues_df['MonthYear'].unique(),
        showfliers=showfliers_on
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
    if showfliers_on:
        plt.savefig(BOXPLOT_ISSUES_PER_MONTH_FILE)
    else:
        plt.savefig(BOXPLOT_ISSUES_PER_MONTH_FILE[:-4] + with_fliers)

    print('ISSUES boxplot succesfully created!')
    plt.close()


def main():
    generate_boxplot_from_excel(True)


if __name__ == "__main__":
    main()