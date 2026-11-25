import os
import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # raiz do repositorio, para importar src

from src.utils import (
    REPOS_DIR, PLOTS_DIR,
    BOXPLOT_PRS_CREATEDAT_PER_MONTH_FILE, BOXPLOT_PRS_MERGEDAT_PER_MONTH_FILE, BOXPLOT_ISSUES_CREATEDAT_PER_MONTH_FILE,
    BOXPLOT_ISSUES_BUG_PER_MONTH_FILE, BOXPLOT_NEW_AUTHORS_PER_MONTH_FILE
)
from src.plots.plot import decimal_comma_axis

BOXPLOT_PRS_MERGEDAT_PER_CREATEDAT_PER_MONTH_FILE = PLOTS_DIR + os.sep + 'boxplot_prs_mergedAt_per_createdAt_per_month.png'
BOXPLOT_ISSUES_BUG_PER_CREATEDAT_PER_MONTH_FILE = PLOTS_DIR + os.sep + 'boxplot_issues_bug_per_createdAt_per_month.png'

# Mesmos meses usados na analise por periodo (create_json_prs_issues.py): 2022 fica de fora.
PERIODS = {
    '03/2018-02/2020': pd.period_range(start='2018-03', end='2020-02', freq='M'),
    '03/2020-02/2022': pd.period_range(start='2020-03', end='2022-02', freq='M'),
    '03/2023-02/2025': pd.period_range(start='2023-03', end='2025-02', freq='M')
}
MONTHS = [month for months in PERIODS.values() for month in months]


def load_monthly_counts():
    """Le, de cada repositorio, as contagens mensais ja gravadas nos JSONs.

    Retorna um DataFrame com uma linha por repositorio e mes.
    """
    records = []
    for repo_name in sorted(os.listdir(REPOS_DIR)):
        repo_path = os.path.join(REPOS_DIR, repo_name)
        if not os.path.isdir(repo_path):
            continue

        with open(os.path.join(repo_path, f'{repo_name}_prs_issues.json'), encoding='utf-8') as f:
            prs_issues_data = json.load(f)
        with open(os.path.join(repo_path, f'{repo_name}_commits_data.json'), encoding='utf-8') as f:
            commits_data = json.load(f)

        metrics_per_month = {
            pd.Period(row['month'], freq='M'): row for row in prs_issues_data.get('metrics_per_month', [])
        }
        new_authors_per_month = {
            pd.Period(pd.to_datetime(month, format='%m/%Y'), freq='M'): count
            for month, count in commits_data.get('new_authors_per_month', {}).items()
        }

        for month in MONTHS:
            metrics = metrics_per_month.get(month, {})
            records.append({
                'Repository': repo_name,
                'Month': month,
                'new_authors': new_authors_per_month.get(month, 0),
                'prs_createdAt': metrics.get('prs_createdAt', 0),
                'prs_mergedAt': metrics.get('prs_mergedAt', 0),
                'issues_createdAt': metrics.get('issues_createdAt', 0),
                'issues_bug': metrics.get('issues_bug', 0)
            })

    df = pd.DataFrame(records)

    # Meses sem PR criado ou sem issue criada nao tem proporcao definida e ficam fora do grafico.
    df['prs_mergedAt_per_createdAt'] = df['prs_mergedAt'] / df['prs_createdAt'].where(df['prs_createdAt'] > 0)
    df['issues_bug_per_createdAt'] = df['issues_bug'] / df['issues_createdAt'].where(df['issues_createdAt'] > 0)
    return df


def generate_monthly_boxplots(outliers=False):
    columns_mapping = {
        'new_authors': BOXPLOT_NEW_AUTHORS_PER_MONTH_FILE,
        'prs_createdAt': BOXPLOT_PRS_CREATEDAT_PER_MONTH_FILE,
        'prs_mergedAt': BOXPLOT_PRS_MERGEDAT_PER_MONTH_FILE,
        'issues_createdAt': BOXPLOT_ISSUES_CREATEDAT_PER_MONTH_FILE,
        'issues_bug': BOXPLOT_ISSUES_BUG_PER_MONTH_FILE,
        'prs_mergedAt_per_createdAt': BOXPLOT_PRS_MERGEDAT_PER_CREATEDAT_PER_MONTH_FILE,
        'issues_bug_per_createdAt': BOXPLOT_ISSUES_BUG_PER_CREATEDAT_PER_MONTH_FILE
    }
    # Razao para PRs integrados/criados e proporcao para issues de bug/totais.
    relative_labels = {
        'prs_mergedAt_per_createdAt': 'Razão',
        'issues_bug_per_createdAt': 'Proporção'
    }

    df = load_monthly_counts()
    df['MonthYear'] = df['Month'].dt.strftime('%m/%Y')
    labels = [month.strftime('%m/%Y') for month in MONTHS]

    for column, output_file in columns_mapping.items():
        if outliers:
            output_file = output_file.replace('.png', '_with_outliers.png')

        plt.figure(figsize=(16, 8))
        ax = sns.boxplot(
            data=df,
            x='MonthYear',
            y=column,
            order=labels,
            showfliers=outliers
        )

        # Separa os tres periodos.
        for last_month in ['02/2020', '02/2022']:
            plt.axvline(x=labels.index(last_month) + 0.5, color='red', linestyle='--', linewidth=2)

        plt.xlabel('Mês')
        if column in relative_labels:
            plt.ylabel(relative_labels[column])
            decimal_comma_axis(ax)
        else:
            plt.ylabel('Quantidade')
        plt.xticks(rotation=90)
        plt.ylim(bottom=0)
        plt.tight_layout()

        plt.savefig(output_file)
        plt.close()


def main():
    generate_monthly_boxplots()


if __name__ == '__main__':
    main()
