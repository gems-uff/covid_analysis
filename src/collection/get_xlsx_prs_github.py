import os
import time
import pandas as pd
import requests
import re
from pprint import pprint

# Importe também SUCCESSFUL_PRS_FILE do seu utils.py
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # raiz do repositorio, para importar src

from src.utils import (
    FILTERED_BY_SAMPLE_SIZE_FILE, 
    GITHUB_TOKEN, 
    GITHUB_GRAPHQL_URL, 
    REPOS_DIR,
    SUCCESSFUL_PRS_FILE
)

# Query GraphQL adaptada para buscar Pull Requests de um repositório específico
PR_QUERY = """
query($owner: String!, $name: String!, $prsPerPage: Int!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    pullRequests(first: $prsPerPage, after: $cursor, orderBy: {field: CREATED_AT, direction: ASC}) {
      pageInfo {
        hasNextPage
        endCursor
      }
      totalCount
      nodes {
        number
        title
        state
        createdAt
        updatedAt
        closedAt
        mergedAt
        author {
          login
        }
        bodyText
      }
    }
  }
}
"""


def clean_excel_string(value):
    if isinstance(value, str):
        return re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F]", "", value)
    return value


def fetch_pull_requests(owner, name):
    """
    Busca todos os Pull Requests de um repositório usando a API v4 e controle AIMD.
    """
    token = GITHUB_TOKEN
    if not token:
        print('Please, set the GITHUB_TOKEN environment variable.')
        exit(1)
        
    headers = {
        'Authorization': f'bearer {token}'
    }

    variables = {
        'owner': owner,
        'name': name,
        'prsPerPage': 1,  # from 1 to 100
        'cursor': None
    }

    # AIMD parameters for auto-tuning the page size
    ai = 1  # slow start: 1, 2, 4, 8 (max)
    md = 0.5
    
    all_prs = []
    has_next_page = True
    total_prs = '?'
    
    while has_next_page:
        print(f'[{owner}/{name}] Trying to retrieve the next {variables["prsPerPage"]} PRs...\nProgress: {len(all_prs)}/{total_prs}')
        
        request_payload = {
            'query': PR_QUERY,
            'variables': variables
        }
        
        response = None
        try:
            response = requests.post(url=GITHUB_GRAPHQL_URL, json=request_payload, headers=headers)
            result = response.json()
        except Exception as e:
            if response:
                print(f'Failed with http code {response.status_code} reason {response.reason}.')
            else:
                print(f'Failed to send the request: {e}')
            
            variables['prsPerPage'] = int(max(1, variables['prsPerPage'] * md))  # using AIMD
            ai = 1  # resetting slow start
            time.sleep(2)
            continue

        if 'Retry-After' in response.headers:  # reached retry limit
            print(f'Waiting for {response.headers["Retry-After"]} seconds before continuing...', end=' ')
            time.sleep(int(response.headers['Retry-After']))

        if 'errors' in result:
            if 'timeout' in result['errors'][0]['message'].lower():  # reached timeout
                print(f'Timeout!', end=' ')
                variables['prsPerPage'] = int(max(1, variables['prsPerPage'] * md))  # using AIMD
                ai = 1  # resetting slow start
                continue
            else:  # some unexpected error (e.g., repo not found or blocked)
                pprint(result['errors'])
                print(f"Skipping {owner}/{name} due to GraphQL errors.")
                break

        if 'data' in result and result['data'] and result['data'].get('repository'):
            pr_data = result['data']['repository']['pullRequests']
            total_prs = pr_data.get('totalCount', '?')

            nodes = pr_data.get('nodes', [])
            
            # Achatar os dados do autor antes de salvar
            for pr in nodes:
                if pr.get('author'):
                    pr['author_login'] = pr['author'].get('login')
                else:
                    pr['author_login'] = None
                pr.pop('author', None)
                
            all_prs.extend(nodes)

            page_info = pr_data['pageInfo']
            variables['cursor'] = page_info['endCursor']
            variables['prsPerPage'] = min(100, variables['prsPerPage'] + ai)  # using AIMD
            ai = min(8, ai * 2)  # slow start

            if not page_info['hasNextPage']:
                print(f'Finished {owner}/{name}. Total PRs coletados: {len(all_prs)}')
                has_next_page = False
        else:
            print(f"No repository data returned for {owner}/{name}.")
            break

        time.sleep(1)  # Wait 1 second before next request
        
    return all_prs


def main():
    os.makedirs(REPOS_DIR, exist_ok=True)

    try:
        df_repos = pd.read_excel(FILTERED_BY_SAMPLE_SIZE_FILE)
    except FileNotFoundError:
        print(f"Arquivo {FILTERED_BY_SAMPLE_SIZE_FILE} não encontrado!")
        return

    if not os.path.exists(SUCCESSFUL_PRS_FILE):
        open(SUCCESSFUL_PRS_FILE, 'w').close()

    with open(SUCCESSFUL_PRS_FILE, "r") as file:
        processed = {line.strip() for line in file}

    repo_count = 0
    total_repos = len(df_repos)

    for _, row in df_repos.iterrows():
        owner = row['owner']
        name = row['name']
        repo_name = f"{owner}/{name}"
        
        if repo_name in processed:
            repo_count += 1
            print(f"{repo_count}/{total_repos} - {repo_name} already has PRs saved, skipping...")
            continue
        
        print(f"\nTrying to fetch PRs {repo_count + 1}/{total_repos} repository: {repo_name}")
        repo_count += 1
        
        prs_data = None
        df_prs = None
        
        try:
            # 1. Coleta os PRs
            prs_data = fetch_pull_requests(owner, name)
            
            if prs_data:
                df_prs = pd.DataFrame(prs_data)
                
                # 2. Converte as datas para o formato do Excel
                date_cols = ["createdAt", "updatedAt", "closedAt", "mergedAt"]
                for col in date_cols:
                    if col in df_prs.columns:
                        df_prs[col] = pd.to_datetime(df_prs[col], errors="coerce", utc=True).dt.tz_convert(None)
                
                # 3. Limpa caracteres inválidos
                df_prs = df_prs.map(clean_excel_string)
                
                # 4. Cria a pasta e salva
                repo_dir_name = f"{owner}_{name}"
                complete_repo_dir = os.path.join(REPOS_DIR, repo_dir_name)
                os.makedirs(complete_repo_dir, exist_ok=True)
                
                excel_path = os.path.join(complete_repo_dir, f"{repo_dir_name}_prs.xlsx")
                df_prs.to_excel(excel_path, index=False)
                print(f"Salvo: {excel_path}")
            
            # Registra sucesso apenas se todo o processo do 'try' der certo
            with open(SUCCESSFUL_PRS_FILE, "a") as file:
                file.write(f"{repo_name}\n")

        except Exception as e:
            print("Error:", e)

        finally:
            # Força a limpeza de memória, útil se df_prs ficar muito grande
            if prs_data is not None:
                del prs_data
            if df_prs is not None:
                del df_prs
            
            import gc
            gc.collect()

    print("Processamento concluído!")


if __name__ == "__main__":
    main()
