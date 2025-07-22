import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def create_comparison_charts():
    """
    Lê o arquivo de métricas consolidadas e cria gráficos comparativos.
    """
    try:
        df = pd.read_csv('metrics.csv')
    except FileNotFoundError:
        print("Erro: O arquivo 'metrics.csv' não foi encontrado.")
        print("Por favor, execute o script principal (main.py) primeiro para gerar os dados.")
        return

    # Cria a pasta para os gráficos de comparação
    output_dir = 'comparison_charts'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Define uma paleta de cores para os períodos
    palette = sns.color_palette("viridis", n_colors=df['period'].nunique())

    # --- Gráfico 1: Média de Merges por Mês (Comparando Períodos) ---
    plt.figure(figsize=(12, 7))
    merges_df = df[df['metric'] == 'merges_per_month']
    avg_merges = merges_df.groupby('period')['value'].mean()
    avg_merges.plot(kind='bar', color=palette)
    plt.title('Média de Merges por Mês (Todos Repositórios)')
    plt.ylabel('Média de Merges')
    plt.xlabel('Período')
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'avg_merges_per_period.png'))
    plt.close()

    # --- Gráfico 2: Média de Novos Contribuidores por Mês (Comparando Períodos) ---
    plt.figure(figsize=(12, 7))
    new_contrib_df = df[df['metric'] == 'new_contributors_per_month']
    avg_new_contrib = new_contrib_df.groupby('period')['value'].mean()
    avg_new_contrib.plot(kind='bar', color=palette)
    plt.title('Média de Novos Contribuidores por Mês (Todos Repositórios)')
    plt.ylabel('Média de Novos Contribuidores')
    plt.xlabel('Período')
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'avg_new_contributors_per_period.png'))
    plt.close()

    # --- Gráfico 3: Total de Merges por Repositório (Comparando Períodos) ---
    total_merges_repo = merges_df.groupby(['repo_name', 'period'])['value'].sum().unstack()
    total_merges_repo.plot(kind='bar', figsize=(15, 8), width=0.8, colormap='viridis')
    plt.title('Total de Merges por Repositório')
    plt.ylabel('Total de Merges')
    plt.xlabel('Repositório')
    plt.xticks(rotation=45, ha='right')
    plt.legend(title='Período')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'total_merges_per_repo.png'))
    plt.close()

    print(f"Gráficos de comparação salvos na pasta '{output_dir}'.")

if __name__ == "__main__":
    # Adiciona seaborn para melhores gráficos
    try:
        import seaborn as sns
    except ImportError:
        print("Instalando a biblioteca seaborn para melhores gráficos...")
        import subprocess
        import sys
        subprocess.check_call([sys.executable, "-m", "pip", "install", "seaborn"])

    create_comparison_charts()
