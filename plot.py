import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

from utils import (
    REPOS_DIR,
    PRS_CREATEDAT_GROUPED_BY_MONTH_FILE, PRS_MERGEDAT_GROUPED_BY_MONTH_FILE, ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE, ISSUES_BUG_GROUPED_BY_MONTH_FILE,
    BOXPLOT_PRS_CREATEDAT_PER_MONTH_FILE, BOXPLOT_PRS_MERGEDAT_PER_MONTH_FILE, BOXPLOT_ISSUES_CREATEDAT_PER_MONTH_FILE, BOXPLOT_ISSUES_BUG_PER_MONTH_FILE, BOXPLOT_NEW_AUTHORS_PER_MONTH_FILE,
    BOXPLOT_PRS_CREATEDAT_PER_PERIOD_FILE, BOXPLOT_PRS_MERGEDAT_PER_PERIOD_FILE, BOXPLOT_ISSUES_CREATEDAT_PER_PERIOD_FILE, BOXPLOT_ISSUES_BUG_PER_PERIOD_FILE, BOXPLOT_NEW_AUTHORS_PER_PERIOD_FILE,
    LINEPLOT_PRS_CREATEDAT_PER_MONTH_FILE, LINEPLOT_PRS_MERGEDAT_PER_MONTH_FILE, LINEPLOT_ISSUES_CREATEDAT_PER_MONTH_FILE, LINEPLOT_ISSUES_BUG_PER_MONTH_FILE, LINEPLOT_NEW_AUTHORS_PER_MONTH_FILE,
    LINEPLOT_ISSUES_COMPARISON_PER_MONTH_FILE
)

def generate_boxplot_per_month():
    showfliers_on = False

    print('Reading excels...')
    prs_createdAt_df = pd.read_excel(PRS_CREATEDAT_GROUPED_BY_MONTH_FILE)
    prs_mergedAt_df = pd.read_excel(PRS_MERGEDAT_GROUPED_BY_MONTH_FILE)
    issues_createdAt_df = pd.read_excel(ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE)
    issues_bug_df = pd.read_excel(ISSUES_BUG_GROUPED_BY_MONTH_FILE)

    counts_prs_createdAt_df = prs_createdAt_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')
    counts_prs_mergedAt_df = prs_mergedAt_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')
    counts_issues_createdAt_df = issues_createdAt_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')
    counts_issues_bug_df = issues_bug_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')

    counts_prs_createdAt_df['SortDate'] = pd.to_datetime(counts_prs_createdAt_df['MonthYear'], format='%m/%Y')
    counts_prs_mergedAt_df['SortDate'] = pd.to_datetime(counts_prs_mergedAt_df['MonthYear'], format='%m/%Y')
    counts_issues_createdAt_df['SortDate'] = pd.to_datetime(counts_issues_createdAt_df['MonthYear'], format='%m/%Y')
    counts_issues_bug_df['SortDate'] = pd.to_datetime(counts_issues_bug_df['MonthYear'], format='%m/%Y')

    counts_prs_createdAt_df = counts_prs_createdAt_df.sort_values('SortDate')
    counts_prs_mergedAt_df = counts_prs_mergedAt_df.sort_values('SortDate')
    counts_issues_createdAt_df = counts_issues_createdAt_df.sort_values('SortDate')
    counts_issues_bug_df = counts_issues_bug_df.sort_values('SortDate')

    prs_createdAt_ordered_months = counts_prs_createdAt_df['MonthYear'].unique().tolist()
    prs_mergedAt_ordered_months = counts_prs_mergedAt_df['MonthYear'].unique().tolist()
    issues_createdAt_ordered_months = counts_issues_createdAt_df['MonthYear'].unique().tolist()
    issues_bug_ordered_months = counts_issues_bug_df['MonthYear'].unique().tolist()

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
    plt.ylim(bottom=0)
    plt.tight_layout()

    print('Saving CREATED AT PULL REQUESTS boxplot...')
    plt.savefig(BOXPLOT_PRS_CREATEDAT_PER_MONTH_FILE)
        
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
    plt.ylim(bottom=0)
    plt.tight_layout()

    print('Saving MERGED AT PULL REQUESTS boxplot...')
    plt.savefig(BOXPLOT_PRS_MERGEDAT_PER_MONTH_FILE)
        
    print('MERGED AT PULL REQUESTS boxplot succesfully created!')
    plt.close()

    # ISSUES CREATEDAT
    print('Creating ISSUES CREATEDAT bloxplot...')
    plt.figure(figsize=(16, 8))

    sns.boxplot(
        data=counts_issues_createdAt_df,
        x='MonthYear',
        y='Count',
        order=counts_issues_createdAt_df['MonthYear'].unique(),
        showfliers=showfliers_on
    )

    if '02/2020' in issues_createdAt_ordered_months:
        idx_1 = issues_createdAt_ordered_months.index('02/2020')
        plt.axvline(x=idx_1 + 0.5, color='red', linestyle='--', linewidth=2)

    if '02/2022' in issues_createdAt_ordered_months:
        idx_2 = issues_createdAt_ordered_months.index('02/2022')
        plt.axvline(x=idx_2 + 0.5, color='red', linestyle='--', linewidth=2)

    plt.xticks(rotation=90)
    plt.ylim(bottom=0)
    plt.tight_layout()

    print('Saving ISSUES CREATEDAT boxplot...')
    plt.savefig(BOXPLOT_ISSUES_CREATEDAT_PER_MONTH_FILE)

    print('ISSUES CREATEDAT boxplot succesfully created!')
    plt.close()

    # ISSUES BUG
    print('Creating ISSUES BUG bloxplot...')
    plt.figure(figsize=(16, 8))

    sns.boxplot(
        data=counts_issues_bug_df,
        x='MonthYear',
        y='Count',
        order=counts_issues_bug_df['MonthYear'].unique(),
        showfliers=showfliers_on
    )

    if '02/2020' in issues_bug_ordered_months:
        idx_1 = issues_bug_ordered_months.index('02/2020')
        plt.axvline(x=idx_1 + 0.5, color='red', linestyle='--', linewidth=2)

    if '02/2022' in issues_bug_ordered_months:
        idx_2 = issues_bug_ordered_months.index('02/2022')
        plt.axvline(x=idx_2 + 0.5, color='red', linestyle='--', linewidth=2)

    plt.xticks(rotation=90)
    plt.ylim(bottom=0)
    plt.tight_layout()

    print('Saving ISSUES BUG boxplot...')
    plt.savefig(BOXPLOT_ISSUES_BUG_PER_MONTH_FILE)

    print('ISSUES BUG boxplot succesfully created!')
    plt.close()


def generate_boxplot_per_period():
    print('Reading excels for the 3-period boxplots...')
    prs_createdAt_df = pd.read_excel(PRS_CREATEDAT_GROUPED_BY_MONTH_FILE)
    prs_mergedAt_df = pd.read_excel(PRS_MERGEDAT_GROUPED_BY_MONTH_FILE)
    issues_createdAt_df = pd.read_excel(ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE)
    issues_bug_df = pd.read_excel(ISSUES_BUG_GROUPED_BY_MONTH_FILE)

    prs_createdAt_df['SortDate'] = pd.to_datetime(prs_createdAt_df['MonthYear'], format='%m/%Y')
    prs_mergedAt_df['SortDate'] = pd.to_datetime(prs_mergedAt_df['MonthYear'], format='%m/%Y')
    issues_createdAt_df['SortDate'] = pd.to_datetime(issues_createdAt_df['MonthYear'], format='%m/%Y')
    issues_bug_df['SortDate'] = pd.to_datetime(issues_bug_df['MonthYear'], format='%m/%Y')

    bins = [pd.Timestamp.min, pd.Timestamp('2020-03-01'), pd.Timestamp('2022-03-01'), pd.Timestamp.max]
    labels = ['03/2018 - 02/2020', '03/2020 - 02/2022', '03/2023 - 02/2025']

    prs_createdAt_df['Period'] = pd.cut(prs_createdAt_df['SortDate'], bins=bins, labels=labels, right=False)
    prs_mergedAt_df['Period'] = pd.cut(prs_mergedAt_df['SortDate'], bins=bins, labels=labels, right=False)
    issues_createdAt_df['Period'] = pd.cut(issues_createdAt_df['SortDate'], bins=bins, labels=labels, right=False)
    issues_bug_df['Period'] = pd.cut(issues_bug_df['SortDate'], bins=bins, labels=labels, right=False)

    counts_prs_createdAt_df = prs_createdAt_df.groupby(['Period', 'Origin'], observed=False).size().reset_index(name='Count')
    counts_prs_mergedAt_df = prs_mergedAt_df.groupby(['Period', 'Origin'], observed=False).size().reset_index(name='Count')
    counts_issues_createdAt_df = issues_createdAt_df.groupby(['Period', 'Origin'], observed=False).size().reset_index(name='Count')
    counts_issues_bug_df = issues_bug_df.groupby(['Period', 'Origin'], observed=False).size().reset_index(name='Count')

    # CREATED AT PULL REQUESTS
    print('Creating CREATED AT PULL REQUESTS boxplot by periods...')
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=counts_prs_createdAt_df, x='Period', y='Count', order=labels, showfliers=False)
    plt.title('Total CREATED AT PULL REQUESTS by Period')
    plt.ylim(bottom=0)
    plt.tight_layout()
    save_path_created = BOXPLOT_PRS_CREATEDAT_PER_PERIOD_FILE
    plt.savefig(save_path_created)
    print(f'Boxplot saved to: {save_path_created}')
    plt.close()

    # MERGED AT PULL REQUESTS
    print('Creating MERGED AT PULL REQUESTS boxplot by periods...')
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=counts_prs_mergedAt_df, x='Period', y='Count', order=labels, showfliers=False)
    plt.title('Total MERGED AT PULL REQUESTS by Period')
    plt.ylim(bottom=0)
    plt.tight_layout()
    save_path_merged = BOXPLOT_PRS_MERGEDAT_PER_PERIOD_FILE
    plt.savefig(save_path_merged)
    print(f'Boxplot saved to: {save_path_merged}')
    plt.close()

    # ISSUES CREATEDAT
    print('Creating ISSUES CREATEDAT boxplot by periods...')
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=counts_issues_createdAt_df, x='Period', y='Count', order=labels, showfliers=False)
    plt.title('Total ISSUES CREATEDAT by Period')
    plt.ylim(bottom=0)
    plt.tight_layout()
    save_path_issues = BOXPLOT_ISSUES_CREATEDAT_PER_PERIOD_FILE
    plt.savefig(save_path_issues)
    print(f'Boxplot saved to: {save_path_issues}')
    plt.close()

    # ISSUES BUG
    print('Creating ISSUES BUG boxplot by periods...')
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=counts_issues_bug_df, x='Period', y='Count', order=labels, showfliers=False)
    plt.title('Total ISSUES BUG by Period')
    plt.ylim(bottom=0)
    plt.tight_layout()
    save_path_issues_bug = BOXPLOT_ISSUES_BUG_PER_PERIOD_FILE
    plt.savefig(save_path_issues_bug)
    print(f'Boxplot saved to: {save_path_issues_bug}')
    plt.close()

    print('All period boxplots successfully created!')


def generate_ordered_boxplot_per_month():
    print('Reading excels for ordered grouped boxplots...')
    prs_createdAt_df = pd.read_excel(PRS_CREATEDAT_GROUPED_BY_MONTH_FILE)
    prs_mergedAt_df = pd.read_excel(PRS_MERGEDAT_GROUPED_BY_MONTH_FILE)
    issues_createdAt_df = pd.read_excel(ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE)
    issues_bug_df = pd.read_excel(ISSUES_BUG_GROUPED_BY_MONTH_FILE)

    counts_prs_createdAt_df = prs_createdAt_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')
    counts_prs_mergedAt_df = prs_mergedAt_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')
    counts_issues_createdAt_df = issues_createdAt_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')
    counts_issues_bug_df = issues_bug_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')

    counts_prs_createdAt_df['SortDate'] = pd.to_datetime(counts_prs_createdAt_df['MonthYear'], format='%m/%Y')
    counts_prs_mergedAt_df['SortDate'] = pd.to_datetime(counts_prs_mergedAt_df['MonthYear'], format='%m/%Y')
    counts_issues_createdAt_df['SortDate'] = pd.to_datetime(counts_issues_createdAt_df['MonthYear'], format='%m/%Y')
    counts_issues_bug_df['SortDate'] = pd.to_datetime(counts_issues_bug_df['MonthYear'], format='%m/%Y')

    dataframes = [counts_prs_createdAt_df, counts_prs_mergedAt_df, counts_issues_createdAt_df, counts_issues_bug_df]
    
    for df in dataframes:
        periods = []
        month_labels = []
        for date in df['SortDate']:
            if pd.Timestamp('2018-03-01') <= date < pd.Timestamp('2020-03-01'):
                periods.append('03/2018 - 02/2020')
                month_idx = (date.year - 2018) * 12 + (date.month - 3) + 1
                month_labels.append(f"Month {month_idx}")
            elif pd.Timestamp('2020-03-01') <= date < pd.Timestamp('2022-03-01'):
                periods.append('03/2020 - 02/2022')
                month_idx = (date.year - 2020) * 12 + (date.month - 3) + 1
                month_labels.append(f"Month {month_idx}")
            elif pd.Timestamp('2023-03-01') <= date < pd.Timestamp('2025-03-01'):
                periods.append('03/2023 - 02/2025')
                month_idx = (date.year - 2023) * 12 + (date.month - 3) + 1
                month_labels.append(f"Month {month_idx}")
            else:
                periods.append(None)
                month_labels.append(None)
                
        df['Period'] = periods
        df['MonthLabel'] = month_labels
        df.dropna(subset=['Period', 'MonthLabel'], inplace=True)

    order_labels = [f"Month {i}" for i in range(1, 25)]
    palette_colors = {
        '03/2018 - 02/2020': 'red',
        '03/2020 - 02/2022': 'green',
        '03/2023 - 02/2025': 'blue'
    }

    # CREATED AT PULL REQUESTS
    print('Creating CREATED AT PULL REQUESTS ordered grouped boxplot...')
    plt.figure(figsize=(20, 8))
    sns.boxplot(
        data=counts_prs_createdAt_df, x='MonthLabel', y='Count', hue='Period',
        order=order_labels, palette=palette_colors, showfliers=False
    )
    plt.title('CREATED AT PULL REQUESTS', fontsize=16)
    plt.xlabel('Evolution (Months relative to the start of the period)', fontsize=12)
    plt.ylabel('Count', fontsize=12)
    plt.xticks(rotation=0)
    plt.legend(title='Periods')
    plt.ylim(bottom=0)
    plt.tight_layout()
    save_path_created = BOXPLOT_PRS_CREATEDAT_PER_MONTH_FILE[:-4] + " (ordered).png"
    plt.savefig(save_path_created)
    plt.close()

    # MERGED AT PULL REQUESTS
    print('Creating MERGED AT PULL REQUESTS ordered grouped boxplot...')
    plt.figure(figsize=(20, 8))
    sns.boxplot(
        data=counts_prs_mergedAt_df, x='MonthLabel', y='Count', hue='Period',
        order=order_labels, palette=palette_colors, showfliers=False
    )
    plt.title('MERGED AT PULL REQUESTS', fontsize=16)
    plt.xlabel('Evolution (Months relative to the start of the period)', fontsize=12)
    plt.ylabel('Count', fontsize=12)
    plt.xticks(rotation=0)
    plt.legend(title='Periods')
    plt.ylim(bottom=0)
    plt.tight_layout()
    save_path_merged = BOXPLOT_PRS_MERGEDAT_PER_MONTH_FILE[:-4] + " (ordered).png"
    plt.savefig(save_path_merged)
    plt.close()
    
    # ISSUES CREATEDAT
    print('Creating ISSUES CREATEDAT ordered grouped boxplot...')
    plt.figure(figsize=(20, 8))
    sns.boxplot(
        data=counts_issues_createdAt_df, x='MonthLabel', y='Count', hue='Period',
        order=order_labels, palette=palette_colors, showfliers=False
    )
    plt.title('ISSUES CREATEDAT', fontsize=16)
    plt.xlabel('Evolution (Months relative to the start of the period)', fontsize=12)
    plt.ylabel('Count', fontsize=12)
    plt.xticks(rotation=0)
    plt.legend(title='Periods')
    plt.ylim(bottom=0)
    plt.tight_layout()
    save_path_issues = BOXPLOT_ISSUES_CREATEDAT_PER_MONTH_FILE[:-4] + " (ordered).png"
    plt.savefig(save_path_issues)
    plt.close()

    # ISSUES BUG
    print('Creating ISSUES BUG ordered grouped boxplot...')
    plt.figure(figsize=(20, 8))
    sns.boxplot(
        data=counts_issues_bug_df, x='MonthLabel', y='Count', hue='Period',
        order=order_labels, palette=palette_colors, showfliers=False
    )
    plt.title('ISSUES BUG', fontsize=16)
    plt.xlabel('Evolution (Months relative to the start of the period)', fontsize=12)
    plt.ylabel('Count', fontsize=12)
    plt.xticks(rotation=0)
    plt.legend(title='Periods')
    plt.ylim(bottom=0)
    plt.tight_layout()
    save_path_issues_bug = BOXPLOT_ISSUES_BUG_PER_MONTH_FILE[:-4] + " (ordered).png"
    plt.savefig(save_path_issues_bug)
    plt.close()

    print('All ordered grouped boxplots successfully created!')


def generate_lineplot_per_month(estimator):
    print(estimator.upper())
    print('Reading excels for ordered lineplots...')
    prs_createdAt_df = pd.read_excel(PRS_CREATEDAT_GROUPED_BY_MONTH_FILE)
    prs_mergedAt_df = pd.read_excel(PRS_MERGEDAT_GROUPED_BY_MONTH_FILE)
    issues_createdAt_df = pd.read_excel(ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE)
    issues_bug_df = pd.read_excel(ISSUES_BUG_GROUPED_BY_MONTH_FILE)

    counts_prs_createdAt_df = prs_createdAt_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')
    counts_prs_mergedAt_df = prs_mergedAt_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')
    counts_issues_createdAt_df = issues_createdAt_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')
    counts_issues_bug_df = issues_bug_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')

    counts_prs_createdAt_df['SortDate'] = pd.to_datetime(counts_prs_createdAt_df['MonthYear'], format='%m/%Y')
    counts_prs_mergedAt_df['SortDate'] = pd.to_datetime(counts_prs_mergedAt_df['MonthYear'], format='%m/%Y')
    counts_issues_createdAt_df['SortDate'] = pd.to_datetime(counts_issues_createdAt_df['MonthYear'], format='%m/%Y')
    counts_issues_bug_df['SortDate'] = pd.to_datetime(counts_issues_bug_df['MonthYear'], format='%m/%Y')

    order_labels = [f"Month {i}" for i in range(1, 25)]

    dataframes = [counts_prs_createdAt_df, counts_prs_mergedAt_df, counts_issues_createdAt_df, counts_issues_bug_df]
    
    for df in dataframes:
        periods = []
        month_labels = []
        for date in df['SortDate']:
            if pd.Timestamp('2018-03-01') <= date < pd.Timestamp('2020-03-01'):
                periods.append('03/2018 - 02/2020')
                month_idx = (date.year - 2018) * 12 + (date.month - 3) + 1
                month_labels.append(f"Month {month_idx}")
            elif pd.Timestamp('2020-03-01') <= date < pd.Timestamp('2022-03-01'):
                periods.append('03/2020 - 02/2022')
                month_idx = (date.year - 2020) * 12 + (date.month - 3) + 1
                month_labels.append(f"Month {month_idx}")
            elif pd.Timestamp('2023-03-01') <= date < pd.Timestamp('2025-03-01'):
                periods.append('03/2023 - 02/2025')
                month_idx = (date.year - 2023) * 12 + (date.month - 3) + 1
                month_labels.append(f"Month {month_idx}")
            else:
                periods.append(None)
                month_labels.append(None)
                
        df['Period'] = periods
        
        df['MonthLabel'] = pd.Categorical(month_labels, categories=order_labels, ordered=True)
        df.dropna(subset=['Period', 'MonthLabel'], inplace=True)

    palette_colors = {
        '03/2018 - 02/2020': 'red',
        '03/2020 - 02/2022': 'green',
        '03/2023 - 02/2025': 'blue'
    }

    # CREATED AT PULL REQUESTS
    print('Creating CREATED AT PULL REQUESTS ordered lineplot...')
    plt.figure(figsize=(16, 8))
    sns.lineplot(
        data=counts_prs_createdAt_df, x='MonthLabel', y='Count', hue='Period',
        palette=palette_colors, marker='o', estimator=estimator, errorbar=None
    )
    plt.margins(x=0)
    plt.title(f'CREATED AT PULL REQUESTS ({estimator.capitalize()})', fontsize=16)
    plt.xlabel('Evolution (Months relative to the start of the period)', fontsize=12)
    plt.ylabel('Total of Created PRs', fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(title='Periods')
    plt.ylim(bottom=0)
    plt.tight_layout()
    save_path_created = LINEPLOT_PRS_CREATEDAT_PER_MONTH_FILE[:-4] + f' ({estimator}).png'
    plt.savefig(save_path_created)
    plt.close()

    # MERGED AT PULL REQUESTS
    print('Creating MERGED AT PULL REQUESTS ordered lineplot...')
    plt.figure(figsize=(16, 8))
    sns.lineplot(
        data=counts_prs_mergedAt_df, x='MonthLabel', y='Count', hue='Period',
        palette=palette_colors, marker='o', estimator=estimator, errorbar=None
    )
    plt.margins(x=0)
    plt.title(f'MERGED AT PULL REQUESTS ({estimator.capitalize()})', fontsize=16)
    plt.xlabel('Evolution (Months relative to the start of the period)', fontsize=12)
    plt.ylabel('Total of Merged PRs', fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(title='Periods')
    plt.ylim(bottom=0)
    plt.tight_layout()
    save_path_merged = LINEPLOT_PRS_MERGEDAT_PER_MONTH_FILE[:-4] + f' ({estimator}).png'
    plt.savefig(save_path_merged)
    plt.close()

    # ISSUES CREATEDAT
    print('Creating ISSUES CREATEDAT ordered lineplot...')
    plt.figure(figsize=(16, 8))
    sns.lineplot(
        data=counts_issues_createdAt_df, x='MonthLabel', y='Count', hue='Period',
        palette=palette_colors, marker='o', estimator=estimator, errorbar=None
    )
    plt.margins(x=0)
    plt.title(f'ISSUES CREATEDAT ({estimator.capitalize()})', fontsize=16)
    plt.xlabel('Evolution (Months relative to the start of the period)', fontsize=12)
    plt.ylabel('Total of Issues (Created At)', fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(title='Periods')
    plt.ylim(bottom=0)
    plt.tight_layout()
    save_path_issues = LINEPLOT_ISSUES_CREATEDAT_PER_MONTH_FILE[:-4] + f' ({estimator}).png'
    plt.savefig(save_path_issues)
    plt.close()

    # ISSUES BUG
    print('Creating ISSUES BUG ordered lineplot...')
    plt.figure(figsize=(16, 8))
    sns.lineplot(
        data=counts_issues_bug_df, x='MonthLabel', y='Count', hue='Period',
        palette=palette_colors, marker='o', estimator=estimator, errorbar=None
    )
    plt.margins(x=0)
    plt.title(f'ISSUES BUG ({estimator.capitalize()})', fontsize=16)
    plt.xlabel('Evolution (Months relative to the start of the period)', fontsize=12)
    plt.ylabel('Total of Issues (Bug)', fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(title='Periods')
    plt.ylim(bottom=0)
    plt.tight_layout()
    save_path_issues_bug = LINEPLOT_ISSUES_BUG_PER_MONTH_FILE[:-4] + f' ({estimator}).png'
    plt.savefig(save_path_issues_bug)
    plt.close()

    print('All ordered lineplots successfully created!')


def generate_issues_comparison_lineplot(estimator):
    print('Reading excels for issues comparison lineplot...')
    issues_createdAt_df = pd.read_excel(ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE)
    issues_bug_df = pd.read_excel(ISSUES_BUG_GROUPED_BY_MONTH_FILE)

    counts_issues_createdAt_df = issues_createdAt_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')
    counts_issues_bug_df = issues_bug_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')

    counts_issues_createdAt_df['SortDate'] = pd.to_datetime(counts_issues_createdAt_df['MonthYear'], format='%m/%Y')
    counts_issues_bug_df['SortDate'] = pd.to_datetime(counts_issues_bug_df['MonthYear'], format='%m/%Y')

    order_labels = [f"Month {i}" for i in range(1, 25)]

    dataframes = [
        (counts_issues_createdAt_df, 'Total'),
        (counts_issues_bug_df, 'Bug')
    ]
    
    processed_dfs = []
    for df, metric_name in dataframes:
        periods = []
        month_labels = []
        for date in df['SortDate']:
            if pd.Timestamp('2018-03-01') <= date < pd.Timestamp('2020-03-01'):
                periods.append('03/2018 - 02/2020')
                month_idx = (date.year - 2018) * 12 + (date.month - 3) + 1
                month_labels.append(f"Month {month_idx}")
            elif pd.Timestamp('2020-03-01') <= date < pd.Timestamp('2022-03-01'):
                periods.append('03/2020 - 02/2022')
                month_idx = (date.year - 2020) * 12 + (date.month - 3) + 1
                month_labels.append(f"Month {month_idx}")
            elif pd.Timestamp('2023-03-01') <= date < pd.Timestamp('2025-03-01'):
                periods.append('03/2023 - 02/2025')
                month_idx = (date.year - 2023) * 12 + (date.month - 3) + 1
                month_labels.append(f"Month {month_idx}")
            else:
                periods.append(None)
                month_labels.append(None)
                
        df['Period'] = periods
        df['MonthLabel'] = pd.Categorical(month_labels, categories=order_labels, ordered=True)
        df['Metric'] = metric_name
        df.dropna(subset=['Period', 'MonthLabel'], inplace=True)
        
        df['Period_Metric'] = df['Period'].astype(str) + " (" + df['Metric'] + ")"
        processed_dfs.append(df)

    combined_df = pd.concat(processed_dfs, ignore_index=True)

    palette_colors = {
        '03/2018 - 02/2020 (Total)': 'red',
        '03/2018 - 02/2020 (Bug)': 'salmon',
        '03/2020 - 02/2022 (Total)': 'green',
        '03/2020 - 02/2022 (Bug)': 'lightgreen',
        '03/2023 - 02/2025 (Total)': 'blue',
        '03/2023 - 02/2025 (Bug)': 'lightskyblue'
    }

    print('Creating ISSUES Comparison ordered lineplot...')
    plt.figure(figsize=(18, 8))
    sns.lineplot(
        data=combined_df, x='MonthLabel', y='Count', hue='Period_Metric',
        palette=palette_colors, marker='o', estimator=estimator, errorbar=None
    )
    plt.margins(x=0)
    plt.title(f'Comparação ISSUES: Total vs Bugs ({estimator.capitalize()})', fontsize=16)
    plt.xlabel('Evolution (Months relative to the start of the period)', fontsize=12)
    plt.ylabel('Count', fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(True, linestyle='--', alpha=0.6)
    
    plt.legend(title='Period/Metric', bbox_to_anchor=(1.01, 1), loc='upper left')
    plt.ylim(bottom=0)
    plt.tight_layout()
    
    save_path = LINEPLOT_ISSUES_COMPARISON_PER_MONTH_FILE[:-4] + f' ({estimator}).png'
    plt.savefig(save_path)
    plt.close()

    print(f'Comparison lineplot successfully created and saved at: {save_path}')


def generate_new_authors_plots(estimator):
    print('Reading _commits_data.txt files for new authors plots...')
    data = []
    
    with os.scandir(REPOS_DIR) as items:
        for item in items:
            if item.is_dir():
                folder = item.name
                txt_path = os.path.join(REPOS_DIR, folder, folder + "_commits_data.txt")
                
                if os.path.exists(txt_path):
                    with open(txt_path, 'r', encoding='utf-8') as f:
                        lines = f.readlines()
                        if len(lines) > 1:
                            for line in lines[1:]:
                                parts = line.strip().split(': ')
                                if len(parts) == 2:
                                    data.append({
                                        'Origin': folder,
                                        'MonthYear': parts[0],
                                        'Count': int(parts[1])
                                    })
                                    
    df = pd.DataFrame(data)
    df['SortDate'] = pd.to_datetime(df['MonthYear'], format='%m/%Y')
    df = df.sort_values('SortDate')

    print('Creating NEW AUTHORS PER MONTH boxplot...')
    plt.figure(figsize=(16, 8))
    sns.boxplot(
        data=df,
        x='MonthYear',
        y='Count',
        order=df['MonthYear'].unique(),
        showfliers=False
    )
    
    ordered_months = df['MonthYear'].unique().tolist()
    
    if '02/2020' in ordered_months:
        idx_1 = ordered_months.index('02/2020')
        plt.axvline(x=idx_1 + 0.5, color='red', linestyle='--', linewidth=2)
        
    if '02/2022' in ordered_months:
        idx_2 = ordered_months.index('02/2022')
        plt.axvline(x=idx_2 + 0.5, color='red', linestyle='--', linewidth=2)
        
    plt.xticks(rotation=90)
    plt.ylim(bottom=0)
    plt.title('NEW AUTHORS PER MONTH', fontsize=16)
    plt.tight_layout()
    plt.savefig(BOXPLOT_NEW_AUTHORS_PER_MONTH_FILE)
    plt.close()
    print('NEW AUTHORS PER MONTH boxplot successfully created!')

    print('Creating NEW AUTHORS by periods boxplot...')
    bins = [pd.Timestamp.min, pd.Timestamp('2020-03-01'), pd.Timestamp('2022-03-01'), pd.Timestamp.max]
    labels = ['03/2018 - 02/2020', '03/2020 - 02/2022', '03/2023 - 02/2025']
    
    df['Period'] = pd.cut(df['SortDate'], bins=bins, labels=labels, right=False)
    period_df = df.groupby(['Period', 'Origin'], observed=False)['Count'].sum().reset_index()
    
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=period_df, x='Period', y='Count', order=labels, showfliers=False)
    plt.title('Total NEW AUTHORS by Period')
    plt.ylim(bottom=0)
    plt.tight_layout()
    plt.savefig(BOXPLOT_NEW_AUTHORS_PER_PERIOD_FILE)
    plt.close()
    print('NEW AUTHORS by periods boxplot successfully created!')

    print('Creating NEW AUTHORS ordered lineplots for all estimators...')
    order_labels = [f"Month {i}" for i in range(1, 25)]
    periods = []
    month_labels = []
    
    for date in df['SortDate']:
        if pd.Timestamp('2018-03-01') <= date < pd.Timestamp('2020-03-01'):
            periods.append('03/2018 - 02/2020')
            month_idx = (date.year - 2018) * 12 + (date.month - 3) + 1
            month_labels.append(f"Month {month_idx}")
        elif pd.Timestamp('2020-03-01') <= date < pd.Timestamp('2022-03-01'):
            periods.append('03/2020 - 02/2022')
            month_idx = (date.year - 2020) * 12 + (date.month - 3) + 1
            month_labels.append(f"Month {month_idx}")
        elif pd.Timestamp('2023-03-01') <= date < pd.Timestamp('2025-03-01'):
            periods.append('03/2023 - 02/2025')
            month_idx = (date.year - 2023) * 12 + (date.month - 3) + 1
            month_labels.append(f"Month {month_idx}")
        else:
            periods.append(None)
            month_labels.append(None)
            
    df['PeriodLine'] = periods
    df['MonthLabel'] = pd.Categorical(month_labels, categories=order_labels, ordered=True)
    line_df = df.dropna(subset=['PeriodLine', 'MonthLabel']).copy()
    
    palette_colors = {
        '03/2018 - 02/2020': 'red',
        '03/2020 - 02/2022': 'green',
        '03/2023 - 02/2025': 'blue'
    }
    
    plt.figure(figsize=(16, 8))
    sns.lineplot(
        data=line_df, x='MonthLabel', y='Count', hue='PeriodLine',
        palette=palette_colors, marker='o', estimator=estimator, errorbar=None
    )
    plt.margins(x=0)
    plt.title(f'NEW AUTHORS ({estimator.capitalize()})', fontsize=16)
    plt.xlabel('Evolution (Months relative to the start of the period)', fontsize=12)
    plt.ylabel('Total of New Authors', fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(title='Periods')
    plt.ylim(bottom=0)
    plt.tight_layout()
    save_path_line = LINEPLOT_NEW_AUTHORS_PER_MONTH_FILE[:-4] + f' ({estimator}).png'
    plt.savefig(save_path_line)
    plt.close()
        
    print('All NEW AUTHORS lineplots successfully created!')


def main():
    generate_ordered_boxplot_per_month()
    generate_boxplot_per_period()
    generate_boxplot_per_month()
    generate_lineplot_per_month('median')
    generate_lineplot_per_month('mean')
    generate_lineplot_per_month('sum')
    generate_issues_comparison_lineplot('median')
    generate_issues_comparison_lineplot('mean')
    generate_issues_comparison_lineplot('sum')
    generate_new_authors_plots('median')
    generate_new_authors_plots('mean')
    generate_new_authors_plots('sum')


if __name__ == "__main__":
    main()