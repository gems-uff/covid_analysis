import os
from dotenv import load_dotenv
from github_api import GitHubAPI
from analysis import analyze_data
from plotting import plot_metrics
import pandas as pd

def main():
    """
    Função principal para orquestrar a mineração de dados do GitHub,
    análise e geração de gráficos.
    """
    load_dotenv()
    github_token = os.getenv("GITHUB_TOKEN")

    if not github_token:
        print("Erro: O token de acesso do GitHub não foi encontrado.")
        print("Por favor, crie um arquivo .env e adicione GITHUB_TOKEN=seu_token.")
        return

    repos = [
        "django/django",
        "pytorch/pytorch",
        "facebook/react",
        "vercel/next.js",
        "spring-projects/spring-boot",
        "jesseduffield/lazygit",
        "microsoft/vscode",
        "kubernetes/kubernetes",
        "tensorflow/tensorflow"
    ]

    periods = {
        "2018-2019": ("2018-01-01T00:00:00Z", "2019-12-31T23:59:59Z"),
        "2020-2021": ("2020-01-01T00:00:00Z", "2021-12-31T23:59:59Z"),
        "2023-2024": ("2023-01-01T00:00:00Z", "2024-12-31T23:59:59Z")
    }

    api = GitHubAPI(github_token)
    all_data = {}

    for repo_name in repos:
        print(f"Minerando dados do repositório: {repo_name}")
        owner, name = repo_name.split('/')
        repo_data = api.get_repository_data(owner, name, periods)
        if repo_data:
            all_data[repo_name] = repo_data

    if not all_data:
        print("Nenhum dado foi coletado. Verifique o token e os nomes dos repositórios.")
        return

    print("Analisando os dados coletados...")
    metrics = analyze_data(all_data, periods)

    print("Gerando os gráficos...")
    plot_metrics(metrics)

    print("Salvando métricas consolidadas...")
    save_metrics_to_csv(metrics)

    print("Análise concluída! Os gráficos foram salvos na pasta 'charts' e os dados em 'metrics.csv'.")

def save_metrics_to_csv(metrics):
    """
    Salva as métricas calculadas em um único arquivo CSV.
    """
    all_metrics_list = []
    for repo_name, repo_metrics in metrics.items():
        for period_name, period_data in repo_metrics.items():
            for metric_name, data in period_data.items():
                if not data.empty:
                    # Converte o índice do tipo Period para string para salvar no CSV
                    data.index = data.index.astype(str)
                    df_metric = data.reset_index()
                    df_metric.columns = ['month', 'value']
                    df_metric['repo_name'] = repo_name
                    df_metric['period'] = period_name
                    df_metric['metric'] = metric_name
                    all_metrics_list.append(df_metric)

    if all_metrics_list:
        final_df = pd.concat(all_metrics_list, ignore_index=True)
        final_df.to_csv('metrics.csv', index=False)


if __name__ == "__main__":
    main()
