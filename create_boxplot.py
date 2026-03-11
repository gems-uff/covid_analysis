import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from utils import PRS_GROUPED_BY_MONTH_FILE, BOXPLOT_PER_MONTH

def generate_boxplot_from_excel():
    print('Reading excel...')
    df = pd.read_excel(PRS_GROUPED_BY_MONTH_FILE)

    counts_df = df.groupby(['MonthYear', 'Origin']).size().reset_index(name='PR_Count')

    counts_df['SortDate'] = pd.to_datetime(counts_df['MonthYear'], format='%m/%Y')
    counts_df = counts_df.sort_values('SortDate')

    ordered_months = counts_df['MonthYear'].unique().tolist()

    print('Creating bloxplot...')
    plt.figure(figsize=(16, 8))

    sns.boxplot(
        data=counts_df,
        x='MonthYear',
        y='PR_Count',
        order=counts_df['MonthYear'].unique()
    )

    if '02/2020' in ordered_months:
        idx_1 = ordered_months.index('02/2020')
        plt.axvline(x=idx_1 + 0.5, color='red', linestyle='--', linewidth=2)

    if '02/2022' in ordered_months:
        idx_2 = ordered_months.index('02/2022')
        plt.axvline(x=idx_2 + 0.5, color='red', linestyle='--', linewidth=2)

    plt.xticks(rotation=90)
    plt.tight_layout()

    print('Saving boxplot...')
    plt.savefig(BOXPLOT_PER_MONTH)
    print('Boxplot succesfully created!')
    plt.close()


def main():
    generate_boxplot_from_excel()


if "__main__":
    main()