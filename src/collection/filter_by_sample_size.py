import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # raiz do repositorio, para importar src

from src.utils import FILTERED_BY_SAMPLE_SIZE_FILE, FILTERED_BY_COMMITS_PRS_ISSUES_FILE, SAMPLE_SIZE, REPOS_DIR
import pandas as pd
import os

def filter_by_sample_size(repos, sample_size):
    filtered_repos = FILTERED_BY_SAMPLE_SIZE_FILE

    df = pd.read_excel(repos)
    
    if len(df) <= sample_size:
        print(f"O arquivo já possui {len(df)} linhas, o que é menor ou igual ao SAMPLE_SIZE ({sample_size}).")
        df.to_excel(filtered_repos, index=False)
        return

    filtered_df = df.sample(n=sample_size).copy()

    filtered_df = filtered_df.sort_values(by="commits")
    
    filtered_df.to_excel(filtered_repos, index=False)
    
    print(f"Amostra de {len(filtered_df)} projetos selecionada de {repos} e salva em {filtered_repos}")


def main():
    os.makedirs(REPOS_DIR, exist_ok=True)

    filter_by_sample_size(FILTERED_BY_COMMITS_PRS_ISSUES_FILE, SAMPLE_SIZE)


if '__main__':
    main()
