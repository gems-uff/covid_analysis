import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from utils import (
    PRS_CREATEDAT_GROUPED_BY_MONTH_FILE, PRS_MERGEDAT_GROUPED_BY_MONTH_FILE, ISSUES_GROUPED_BY_MONTH_FILE,
    BOXPLOT_PRS_CREATEDAT_PER_MONTH_FILE, BOXPLOT_PRS_MERGEDAT_PER_MONTH_FILE, BOXPLOT_ISSUES_CREATEDAT_PER_MONTH_FILE,
    BOXPLOT_PRS_CREATEDAT_PER_PERIOD_FILE, BOXPLOT_PRS_MERGEDAT_PER_PERIOD_FILE, BOXPLOT_ISSUES_CREATEDAT_PER_PERIOD_FILE,
    LINEPLOT_PRS_CREATEDAT_PER_MONTH_FILE, LINEPLOT_PRS_MERGEDAT_PER_MONTH_FILE, LINEPLOT_ISSUES_CREATEDAT_PER_MONTH_FILE
)

def generate_boxplot_per_month():
    showfliers_on = False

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
    plt.tight_layout()

    print('Saving MERGED AT PULL REQUESTS boxplot...')
    plt.savefig(BOXPLOT_PRS_MERGEDAT_PER_MONTH_FILE)
        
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
    plt.savefig(BOXPLOT_ISSUES_CREATEDAT_PER_MONTH_FILE)

    print('ISSUES boxplot succesfully created!')
    plt.close()


def generate_boxplot_per_period():
    print('Reading excels for the 3-period boxplots...')
    prs_createdAt_df = pd.read_excel(PRS_CREATEDAT_GROUPED_BY_MONTH_FILE)
    prs_mergedAt_df = pd.read_excel(PRS_MERGEDAT_GROUPED_BY_MONTH_FILE)
    issues_df = pd.read_excel(ISSUES_GROUPED_BY_MONTH_FILE)

    # 1. Convertendo para datetime direto nos dataframes originais para classificar os períodos
    prs_createdAt_df['SortDate'] = pd.to_datetime(prs_createdAt_df['MonthYear'], format='%m/%Y')
    prs_mergedAt_df['SortDate'] = pd.to_datetime(prs_mergedAt_df['MonthYear'], format='%m/%Y')
    issues_df['SortDate'] = pd.to_datetime(issues_df['MonthYear'], format='%m/%Y')

    # 2. Definindo os limites exatos das datas e os nomes dos períodos
    # right=False garante que o mês do limite superior não seja incluído no período anterior
    bins = [pd.Timestamp.min, pd.Timestamp('2020-03-01'), pd.Timestamp('2022-03-01'), pd.Timestamp.max]
    labels = ['03/2018 - 02/2020', '03/2020 - 02/2022', '03/2023 - 02/2025']

    # 3. Criando a coluna 'Period' nos dataframes originais
    prs_createdAt_df['Period'] = pd.cut(prs_createdAt_df['SortDate'], bins=bins, labels=labels, right=False)
    prs_mergedAt_df['Period'] = pd.cut(prs_mergedAt_df['SortDate'], bins=bins, labels=labels, right=False)
    issues_df['Period'] = pd.cut(issues_df['SortDate'], bins=bins, labels=labels, right=False)

    # 4. Agrupando por Período e Repositório, somando tudo (ignorando a quebra mensal)
    # observed=False evita avisos no Pandas ao lidar com categorias geradas pelo pd.cut
    counts_prs_createdAt_df = prs_createdAt_df.groupby(['Period', 'Origin'], observed=False).size().reset_index(name='Count')
    counts_prs_mergedAt_df = prs_mergedAt_df.groupby(['Period', 'Origin'], observed=False).size().reset_index(name='Count')
    counts_issues_df = issues_df.groupby(['Period', 'Origin'], observed=False).size().reset_index(name='Count')

    # ==========================================
    # CREATED AT PULL REQUESTS
    # ==========================================
    print('Creating CREATED AT PULL REQUESTS boxplot by periods...')
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=counts_prs_createdAt_df, x='Period', y='Count', order=labels, showfliers=False)
    plt.title('Total CREATED AT PULL REQUESTS per Repository by Period')
    plt.tight_layout()
    save_path_created = BOXPLOT_PRS_CREATEDAT_PER_PERIOD_FILE
    plt.savefig(save_path_created)
    print(f'Boxplot saved to: {save_path_created}')
    plt.close()

    # ==========================================
    # MERGED AT PULL REQUESTS
    # ==========================================
    print('Creating MERGED AT PULL REQUESTS boxplot by periods...')
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=counts_prs_mergedAt_df, x='Period', y='Count', order=labels, showfliers=False)
    plt.title('Total MERGED AT PULL REQUESTS per Repository by Period')
    plt.tight_layout()
    save_path_merged = BOXPLOT_PRS_MERGEDAT_PER_PERIOD_FILE
    plt.savefig(save_path_merged)
    print(f'Boxplot saved to: {save_path_merged}')
    plt.close()

    # ==========================================
    # ISSUES
    # ==========================================
    print('Creating ISSUES boxplot by periods...')
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=counts_issues_df, x='Period', y='Count', order=labels, showfliers=False)
    plt.title('Total ISSUES per Repository by Period')
    plt.tight_layout()
    save_path_issues = BOXPLOT_ISSUES_CREATEDAT_PER_PERIOD_FILE
    plt.savefig(save_path_issues)
    print(f'Boxplot saved to: {save_path_issues}')
    plt.close()

    print('All period boxplots successfully created!')


def generate_ordered_boxplot_per_month():
    print('Reading excels for ordered grouped boxplots...')
    prs_createdAt_df = pd.read_excel(PRS_CREATEDAT_GROUPED_BY_MONTH_FILE)
    prs_mergedAt_df = pd.read_excel(PRS_MERGEDAT_GROUPED_BY_MONTH_FILE)
    issues_df = pd.read_excel(ISSUES_GROUPED_BY_MONTH_FILE)

    counts_prs_createdAt_df = prs_createdAt_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')
    counts_prs_mergedAt_df = prs_mergedAt_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')
    counts_issues_df = issues_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')

    counts_prs_createdAt_df['SortDate'] = pd.to_datetime(counts_prs_createdAt_df['MonthYear'], format='%m/%Y')
    counts_prs_mergedAt_df['SortDate'] = pd.to_datetime(counts_prs_mergedAt_df['MonthYear'], format='%m/%Y')
    counts_issues_df['SortDate'] = pd.to_datetime(counts_issues_df['MonthYear'], format='%m/%Y')

    # Processar os dataframes iterando sobre eles
    dataframes = [counts_prs_createdAt_df, counts_prs_mergedAt_df, counts_issues_df]
    
    for df in dataframes:
        periods = []
        month_labels = []
        for date in df['SortDate']:
            if pd.Timestamp('2018-03-01') <= date < pd.Timestamp('2020-03-01'):
                periods.append('03/2018 - 02/2020')
                month_idx = (date.year - 2018) * 12 + (date.month - 3) + 1
                month_labels.append(f"{month_idx}º mês")
            elif pd.Timestamp('2020-03-01') <= date < pd.Timestamp('2022-03-01'):
                periods.append('03/2020 - 02/2022')
                month_idx = (date.year - 2020) * 12 + (date.month - 3) + 1
                month_labels.append(f"{month_idx}º mês")
            elif pd.Timestamp('2023-03-01') <= date < pd.Timestamp('2025-03-01'):
                periods.append('03/2023 - 02/2025')
                month_idx = (date.year - 2023) * 12 + (date.month - 3) + 1
                month_labels.append(f"{month_idx}º mês")
            else:
                periods.append(None)
                month_labels.append(None)
                
        df['Period'] = periods
        df['MonthLabel'] = month_labels
        df.dropna(subset=['Period', 'MonthLabel'], inplace=True)

    # Configuração da ordem do Eixo X e das cores exatas pedidas
    order_labels = [f"{i}º mês" for i in range(1, 25)]
    palette_colors = {
        '03/2018 - 02/2020': 'red',
        '03/2020 - 02/2022': 'green',
        '03/2023 - 02/2025': 'blue'
    }

    # ==========================================
    # 1. CREATED AT PULL REQUESTS
    # ==========================================
    print('Creating CREATED AT PULL REQUESTS ordered grouped boxplot...')
    plt.figure(figsize=(20, 8))
    sns.boxplot(
        data=counts_prs_createdAt_df, x='MonthLabel', y='Count', hue='Period',
        order=order_labels, palette=palette_colors, showfliers=False
    )
    plt.title('CREATED AT PULL REQUESTS: Comparação do n-ésimo mês', fontsize=16)
    plt.xlabel('Evolução (Mês relativo ao início do período)', fontsize=12)
    plt.ylabel('Count', fontsize=12)
    plt.xticks(rotation=0)
    plt.legend(title='Períodos')
    plt.tight_layout()
    save_path_created = BOXPLOT_PRS_CREATEDAT_PER_MONTH_FILE[:-4] + " (ordered).png"
    plt.savefig(save_path_created)
    plt.close()

    # ==========================================
    # 2. MERGED AT PULL REQUESTS
    # ==========================================
    print('Creating MERGED AT PULL REQUESTS ordered grouped boxplot...')
    plt.figure(figsize=(20, 8))
    sns.boxplot(
        data=counts_prs_mergedAt_df, x='MonthLabel', y='Count', hue='Period',
        order=order_labels, palette=palette_colors, showfliers=False
    )
    plt.title('MERGED AT PULL REQUESTS: Comparação do n-ésimo mês', fontsize=16)
    plt.xlabel('Evolução (Mês relativo ao início do período)', fontsize=12)
    plt.ylabel('Count', fontsize=12)
    plt.xticks(rotation=0)
    plt.legend(title='Períodos')
    plt.tight_layout()
    save_path_merged = BOXPLOT_PRS_MERGEDAT_PER_MONTH_FILE[:-4] + " (ordered).png"
    plt.savefig(save_path_merged)
    plt.close()

    # ==========================================
    # 3. ISSUES
    # ==========================================
    print('Creating ISSUES ordered grouped boxplot...')
    plt.figure(figsize=(20, 8))
    sns.boxplot(
        data=counts_issues_df, x='MonthLabel', y='Count', hue='Period',
        order=order_labels, palette=palette_colors, showfliers=False
    )
    plt.title('ISSUES: Comparação do n-ésimo mês', fontsize=16)
    plt.xlabel('Evolução (Mês relativo ao início do período)', fontsize=12)
    plt.ylabel('Count', fontsize=12)
    plt.xticks(rotation=0)
    plt.legend(title='Períodos')
    plt.tight_layout()
    save_path_issues = BOXPLOT_ISSUES_CREATEDAT_PER_MONTH_FILE[:-4] + " (ordered).png"
    plt.savefig(save_path_issues)
    plt.close()

    print('All ordered grouped boxplots successfully created!')


def generate_lineplot_per_month():
    print('Reading excels for ordered lineplots...')
    prs_createdAt_df = pd.read_excel(PRS_CREATEDAT_GROUPED_BY_MONTH_FILE)
    prs_mergedAt_df = pd.read_excel(PRS_MERGEDAT_GROUPED_BY_MONTH_FILE)
    issues_df = pd.read_excel(ISSUES_GROUPED_BY_MONTH_FILE)

    counts_prs_createdAt_df = prs_createdAt_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')
    counts_prs_mergedAt_df = prs_mergedAt_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')
    counts_issues_df = issues_df.groupby(['MonthYear', 'Origin']).size().reset_index(name='Count')

    counts_prs_createdAt_df['SortDate'] = pd.to_datetime(counts_prs_createdAt_df['MonthYear'], format='%m/%Y')
    counts_prs_mergedAt_df['SortDate'] = pd.to_datetime(counts_prs_mergedAt_df['MonthYear'], format='%m/%Y')
    counts_issues_df['SortDate'] = pd.to_datetime(counts_issues_df['MonthYear'], format='%m/%Y')

    # Lista para forçar a ordem correta no Eixo X do gráfico de linhas
    order_labels = [f"{i}º mês" for i in range(1, 25)]

    # Processar os dataframes iterando sobre eles
    dataframes = [counts_prs_createdAt_df, counts_prs_mergedAt_df, counts_issues_df]
    
    for df in dataframes:
        periods = []
        month_labels = []
        for date in df['SortDate']:
            if pd.Timestamp('2018-03-01') <= date < pd.Timestamp('2020-03-01'):
                periods.append('03/2018 - 02/2020')
                month_idx = (date.year - 2018) * 12 + (date.month - 3) + 1
                month_labels.append(f"{month_idx}º mês")
            elif pd.Timestamp('2020-03-01') <= date < pd.Timestamp('2022-03-01'):
                periods.append('03/2020 - 02/2022')
                month_idx = (date.year - 2020) * 12 + (date.month - 3) + 1
                month_labels.append(f"{month_idx}º mês")
            elif pd.Timestamp('2023-03-01') <= date < pd.Timestamp('2025-03-01'):
                periods.append('03/2023 - 02/2025')
                month_idx = (date.year - 2023) * 12 + (date.month - 3) + 1
                month_labels.append(f"{month_idx}º mês")
            else:
                periods.append(None)
                month_labels.append(None)
                
        df['Period'] = periods
        
        # Converte para uma categoria ordenada para o lineplot não embaralhar o eixo X
        df['MonthLabel'] = pd.Categorical(month_labels, categories=order_labels, ordered=True)
        df.dropna(subset=['Period', 'MonthLabel'], inplace=True)

    # Configuração das cores
    palette_colors = {
        '03/2018 - 02/2020': 'red',
        '03/2020 - 02/2022': 'green',
        '03/2023 - 02/2025': 'blue'
    }

    # ==========================================
    # 1. CREATED AT PULL REQUESTS
    # ==========================================
    print('Creating CREATED AT PULL REQUESTS ordered lineplot...')
    plt.figure(figsize=(16, 8))
    sns.lineplot(
        data=counts_prs_createdAt_df, x='MonthLabel', y='Count', hue='Period',
        palette=palette_colors, marker='o', estimator='sum', errorbar=None
    )
    plt.title('CREATED AT PULL REQUESTS: Tendência do n-ésimo mês (Volume Total)', fontsize=16)
    plt.xlabel('Evolução (Mês relativo ao início do período)', fontsize=12)
    plt.ylabel('Total de PRs Criados', fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(title='Períodos')
    plt.tight_layout()
    save_path_created = LINEPLOT_PRS_CREATEDAT_PER_MONTH_FILE
    plt.savefig(save_path_created)
    plt.close()

    # ==========================================
    # 2. MERGED AT PULL REQUESTS
    # ==========================================
    print('Creating MERGED AT PULL REQUESTS ordered lineplot...')
    plt.figure(figsize=(16, 8))
    sns.lineplot(
        data=counts_prs_mergedAt_df, x='MonthLabel', y='Count', hue='Period',
        palette=palette_colors, marker='o', estimator='sum', errorbar=None
    )
    plt.title('MERGED AT PULL REQUESTS: Tendência do n-ésimo mês (Volume Total)', fontsize=16)
    plt.xlabel('Evolução (Mês relativo ao início do período)', fontsize=12)
    plt.ylabel('Total de PRs Mesclados', fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(title='Períodos')
    plt.tight_layout()
    save_path_merged = LINEPLOT_PRS_MERGEDAT_PER_MONTH_FILE
    plt.savefig(save_path_merged)
    plt.close()

    # ==========================================
    # 3. ISSUES
    # ==========================================
    print('Creating ISSUES ordered lineplot...')
    plt.figure(figsize=(16, 8))
    sns.lineplot(
        data=counts_issues_df, x='MonthLabel', y='Count', hue='Period',
        palette=palette_colors, marker='o', estimator='sum', errorbar=None
    )
    plt.title('ISSUES: Tendência do n-ésimo mês (Volume Total)', fontsize=16)
    plt.xlabel('Evolução (Mês relativo ao início do período)', fontsize=12)
    plt.ylabel('Total de Issues', fontsize=12)
    plt.xticks(rotation=45)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend(title='Períodos')
    plt.tight_layout()
    save_path_issues = LINEPLOT_ISSUES_CREATEDAT_PER_MONTH_FILE
    plt.savefig(save_path_issues)
    plt.close()

    print('All ordered lineplots successfully created!')


def main():
    # generate_ordered_boxplot_per_month()
    # generate_boxplot_per_period()
    # generate_boxplot_per_month()
    generate_lineplot_per_month()


if __name__ == "__main__":
    main()