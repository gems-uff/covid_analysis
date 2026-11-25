import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.ticker import FuncFormatter

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # raiz do repositorio, para importar src

from src.utils import (
    BOXPLOT_PRS_CREATEDAT_PER_PERIOD_FILE, BOXPLOT_PRS_MERGEDAT_PER_PERIOD_FILE, BOXPLOT_ISSUES_CREATEDAT_PER_PERIOD_FILE, BOXPLOT_ISSUES_BUG_PER_PERIOD_FILE, BOXPLOT_NEW_AUTHORS_PER_PERIOD_FILE,
    ALL_PRS_CREATEDAT_PER_PERIOD_FILE, ALL_PRS_MERGEDAT_PER_PERIOD_FILE, ALL_ISSUES_CREATEDAT_PER_PERIOD_FILE, ALL_ISSUES_BUG_PER_PERIOD_FILE, ALL_NEW_AUTHORS_PER_PERIOD_FILE,
    ALL_ISSUES_BUG_PER_CREATEDAT_PER_PERIOD_FILE, ALL_PRS_MERGEDAT_PER_CREATEDAT_PER_PERIOD_FILE, BOXPLOT_ISSUES_BUG_PER_CREATEDAT_PER_PERIOD_FILE, BOXPLOT_PRS_MERGEDAT_PER_CREATEDAT_PER_PERIOD_FILE
)


def format_value(value):
    """Formata um valor no padrao brasileiro, sem casas decimais inuteis.

    82.0 -> '82'        31.25 -> '31,25'        0.466 -> '0,466'
    """
    text = f'{value:.3f}'.rstrip('0').rstrip('.')
    return text.replace('.', ',')


def decimal_comma_axis(ax):
    """Usa virgula decimal no eixo y, com duas casas: 0.05 -> '0,05'."""
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f'{value:.2f}'.replace('.', ',')))


def set_ylabel(ax, input_file):
    """Razao para PRs integrados/criados, proporcao para issues de bug/totais e quantidade para o resto.

    As duas metricas relativas tambem recebem virgula decimal no eixo y.
    """
    if input_file == ALL_PRS_MERGEDAT_PER_CREATEDAT_PER_PERIOD_FILE:
        ax.set_ylabel('Razão')
        decimal_comma_axis(ax)
    elif input_file == ALL_ISSUES_BUG_PER_CREATEDAT_PER_PERIOD_FILE:
        ax.set_ylabel('Proporção')
        decimal_comma_axis(ax)
    else:
        ax.set_ylabel('Quantidade')


def generate_period_boxplots(outliers=False):
    files_mapping = {
        ALL_NEW_AUTHORS_PER_PERIOD_FILE: BOXPLOT_NEW_AUTHORS_PER_PERIOD_FILE if not outliers else BOXPLOT_NEW_AUTHORS_PER_PERIOD_FILE.replace('.png', '_with_outliers.png'),
        ALL_PRS_CREATEDAT_PER_PERIOD_FILE: BOXPLOT_PRS_CREATEDAT_PER_PERIOD_FILE if not outliers else BOXPLOT_PRS_CREATEDAT_PER_PERIOD_FILE.replace('.png', '_with_outliers.png'),
        ALL_PRS_MERGEDAT_PER_PERIOD_FILE: BOXPLOT_PRS_MERGEDAT_PER_PERIOD_FILE if not outliers else BOXPLOT_PRS_MERGEDAT_PER_PERIOD_FILE.replace('.png', '_with_outliers.png'),
        ALL_ISSUES_CREATEDAT_PER_PERIOD_FILE: BOXPLOT_ISSUES_CREATEDAT_PER_PERIOD_FILE if not outliers else BOXPLOT_ISSUES_CREATEDAT_PER_PERIOD_FILE.replace('.png', '_with_outliers.png'),
        ALL_ISSUES_BUG_PER_PERIOD_FILE: BOXPLOT_ISSUES_BUG_PER_PERIOD_FILE if not outliers else BOXPLOT_ISSUES_BUG_PER_PERIOD_FILE.replace('.png', '_with_outliers.png'),
        ALL_ISSUES_BUG_PER_CREATEDAT_PER_PERIOD_FILE: BOXPLOT_ISSUES_BUG_PER_CREATEDAT_PER_PERIOD_FILE if not outliers else BOXPLOT_ISSUES_BUG_PER_CREATEDAT_PER_PERIOD_FILE.replace('.png', '_with_outliers.png'),
        ALL_PRS_MERGEDAT_PER_CREATEDAT_PER_PERIOD_FILE: BOXPLOT_PRS_MERGEDAT_PER_CREATEDAT_PER_PERIOD_FILE if not outliers else BOXPLOT_PRS_MERGEDAT_PER_CREATEDAT_PER_PERIOD_FILE.replace('.png', '_with_outliers.png')
    }

    labels = ['03/2018-02/2020', '03/2020-02/2022', '03/2023-02/2025']

    for input_file, output_file in files_mapping.items():
        df = pd.read_excel(input_file)
        
        melted_df = df.melt(
            id_vars=['Repository'], 
            value_vars=labels, 
            var_name='Period', 
            value_name='Count'
        )

        plt.figure(figsize=(10, 6))
        ax = sns.boxplot(
            data=melted_df,
            x='Period',
            y='Count',
            order=labels,
            showfliers=outliers
        )

        plt.xlabel('Período')
        set_ylabel(ax, input_file)
        plt.ylim(bottom=0)
        plt.tight_layout()
        
        plt.savefig(output_file)
        plt.close()


def generate_period_boxplots_with_values():
    files_mapping = {
        ALL_NEW_AUTHORS_PER_PERIOD_FILE: BOXPLOT_NEW_AUTHORS_PER_PERIOD_FILE.replace('.png', '_with_values.png'),
        ALL_PRS_CREATEDAT_PER_PERIOD_FILE: BOXPLOT_PRS_CREATEDAT_PER_PERIOD_FILE.replace('.png', '_with_values.png'),
        ALL_PRS_MERGEDAT_PER_PERIOD_FILE: BOXPLOT_PRS_MERGEDAT_PER_PERIOD_FILE.replace('.png', '_with_values.png'),
        ALL_ISSUES_CREATEDAT_PER_PERIOD_FILE: BOXPLOT_ISSUES_CREATEDAT_PER_PERIOD_FILE.replace('.png', '_with_values.png'),
        ALL_ISSUES_BUG_PER_PERIOD_FILE: BOXPLOT_ISSUES_BUG_PER_PERIOD_FILE.replace('.png', '_with_values.png'),
        ALL_ISSUES_BUG_PER_CREATEDAT_PER_PERIOD_FILE: BOXPLOT_ISSUES_BUG_PER_CREATEDAT_PER_PERIOD_FILE.replace('.png', '_with_values.png'),
        ALL_PRS_MERGEDAT_PER_CREATEDAT_PER_PERIOD_FILE: BOXPLOT_PRS_MERGEDAT_PER_CREATEDAT_PER_PERIOD_FILE.replace('.png', '_with_values.png')
    }

    labels = ['03/2018-02/2020', '03/2020-02/2022', '03/2023-02/2025']

    for input_file, output_file in files_mapping.items():
        df = pd.read_excel(input_file)
        
        melted_df = df.melt(
            id_vars=['Repository'], 
            value_vars=labels, 
            var_name='Period', 
            value_name='Count'
        )

        plt.figure(figsize=(9, 6))
        ax = sns.boxplot(
            data=melted_df, 
            x='Period', 
            y='Count', 
            order=labels, 
            showfliers=False
        )

        for tick, label in enumerate(labels):
            group_data = melted_df[melted_df['Period'] == label]['Count'].dropna()
            
            if not group_data.empty:
                q1 = group_data.quantile(0.25)
                median = group_data.median()
                q3 = group_data.quantile(0.75)
                iqr = q3 - q1
                
                lower_whisker = group_data[group_data >= (q1 - 1.5 * iqr)].min()
                upper_whisker = group_data[group_data <= (q3 + 1.5 * iqr)].max()

                if pd.isna(upper_whisker): upper_whisker = q3
                if pd.isna(lower_whisker): lower_whisker = q1

                offset = 0.35
                bbox_props = dict(boxstyle="round,pad=0.2", fc="white", ec="gray", alpha=0.9)
                
                ax.text(tick + offset, upper_whisker, format_value(upper_whisker), va='center', ha='left', fontsize=14, bbox=bbox_props)
                ax.text(tick + offset, q3, format_value(q3), va='center', ha='left', fontsize=14, bbox=bbox_props)
                ax.text(tick + offset, median, format_value(median), va='center', ha='left', fontsize=14, bbox=bbox_props)
                ax.text(tick + offset, q1, format_value(q1), va='center', ha='left', fontsize=14, bbox=bbox_props)
                ax.text(tick + offset, lower_whisker, format_value(lower_whisker), va='center', ha='left', fontsize=14, bbox=bbox_props)

        # Abre espaco a direita para os rotulos do ultimo periodo.
        ax.set_xlim(-0.5, len(labels) - 0.5 + 0.45)

        plt.xlabel('Período')
        set_ylabel(ax, input_file)
        plt.ylim(bottom=0)
        plt.tight_layout()
        
        plt.savefig(output_file)
        plt.close()


def main():
    generate_period_boxplots()
    generate_period_boxplots_with_values()


if __name__ == '__main__':
    main()
