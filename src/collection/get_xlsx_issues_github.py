import os
import time
import pandas as pd
import requests
import re
from pprint import pprint

# Importando o arquivo correto de Issues do utils.py
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # raiz do repositorio, para importar src

from src.utils import (
    FILTERED_BY_SAMPLE_SIZE_FILE, 
    GITHUB_TOKEN, 
    GITHUB_GRAPHQL_URL, 
    REPOS_DIR,
    SUCCESSFUL_ISSUES_FILE
)

# Query GraphQL enxuta e focada em Issues
ISSUE_QUERY = """
query($owner: String!, $name: String!, $itemsPerPage: Int!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    issues(first: $itemsPerPage, after: $cursor, orderBy: {field: CREATED_AT, direction: ASC}) {
      pageInfo {
        hasNextPage
        endCursor
      }
      totalCount
      nodes {
        number
        title
        state
        stateReason
        createdAt
        updatedAt
        closedAt
        url
        bodyText
        authorAssociation
        author {
          login
        }
        issueType {
          name
        }
        labels(first: 20) {
          nodes {
            name
          }
        }
        comments {
          totalCount
        }
        reactions {
          totalCount
        }
      }
    }
  }
}
"""


def clean_excel_string(value):
    if isinstance(value, str):
        return re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F]", "", value)
    return value


def fetch_issues(owner, name):
    """
    Busca todas as Issues de um repositório usando a API v4 e controle AIMD.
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
        'itemsPerPage': 1,  # from 1 to 100
        'cursor': None
    }

    # AIMD parameters for auto-tuning the page size
    ai = 1  # slow start: 1, 2, 4, 8 (max)
    md = 0.5
    
    all_issues = []
    has_next_page = True
    total_issues = '?'
    
    while has_next_page:
        print(f'[{owner}/{name}] Trying to retrieve the next {variables["itemsPerPage"]} issues...\nProgress: {len(all_issues)}/{total_issues}')
        
        request_payload = {
            'query': ISSUE_QUERY,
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
            
            variables['itemsPerPage'] = int(max(1, variables['itemsPerPage'] * md))  # using AIMD
            ai = 1  # resetting slow start
            time.sleep(2)
            continue

        if 'Retry-After' in response.headers:  # reached retry limit
            print(f'Waiting for {response.headers["Retry-After"]} seconds before continuing...', end=' ')
            time.sleep(int(response.headers['Retry-After']))

        if 'errors' in result:
            if 'timeout' in result['errors'][0]['message'].lower():  # reached timeout
                print(f'Timeout!', end=' ')
                variables['itemsPerPage'] = int(max(1, variables['itemsPerPage'] * md))  # using AIMD
                ai = 1  # resetting slow start
                continue
            else:  # some unexpected error (e.g., repo not found or blocked)
                pprint(result['errors'])
                print(f"Skipping {owner}/{name} due to GraphQL errors.")
                break

        if 'data' in result and result['data'] and result['data'].get('repository'):
            issues_data = result['data']['repository']['issues']
            total_issues = issues_data.get('totalCount', '?')

            nodes = issues_data.get('nodes', [])
            
            # Achatar os dados aninhados antes de salvar no Excel
            for issue in nodes:
                # 1. Author
                if issue.get('author'):
                    issue['author_login'] = issue['author'].get('login')
                else:
                    issue['author_login'] = None
                issue.pop('author', None)
                
                # 2. Issue Type
                if issue.get('issueType'):
                    issue['issueType_name'] = issue['issueType'].get('name')
                else:
                    issue['issueType_name'] = None
                issue.pop('issueType', None)
                
                # 3. Labels (Convertendo lista de dicionários para string separada por vírgula)
                labels_nodes = issue.get('labels', {}).get('nodes', [])
                if labels_nodes:
                    issue['labels_list'] = ", ".join([label.get('name', '') for label in labels_nodes])
                else:
                    issue['labels_list'] = None
                issue.pop('labels', None)
                
                # 4. Comments (Extraindo apenas o totalCount)
                if issue.get('comments'):
                    issue['comments_count'] = issue['comments'].get('totalCount', 0)
                else:
                    issue['comments_count'] = 0
                issue.pop('comments', None)
                
                # 5. Reactions (Extraindo apenas o totalCount)
                if issue.get('reactions'):
                    issue['reactions_count'] = issue['reactions'].get('totalCount', 0)
                else:
                    issue['reactions_count'] = 0
                issue.pop('reactions', None)
                
            all_issues.extend(nodes)

            page_info = issues_data['pageInfo']
            variables['cursor'] = page_info['endCursor']
            variables['itemsPerPage'] = min(100, variables['itemsPerPage'] + ai)  # using AIMD
            ai = min(8, ai * 2)  # slow start

            if not page_info['hasNextPage']:
                print(f'Finished {owner}/{name}. Total Issues coletadas: {len(all_issues)}')
                has_next_page = False
        else:
            print(f"No repository data returned for {owner}/{name}.")
            break

        time.sleep(1)  # Wait 1 second before next request
        
    return all_issues


def main():
    os.makedirs(REPOS_DIR, exist_ok=True)

    try:
        df_repos = pd.read_excel(FILTERED_BY_SAMPLE_SIZE_FILE)
    except FileNotFoundError:
        print(f"Arquivo {FILTERED_BY_SAMPLE_SIZE_FILE} não encontrado!")
        return

    if not os.path.exists(SUCCESSFUL_ISSUES_FILE):
        open(SUCCESSFUL_ISSUES_FILE, 'w').close()

    with open(SUCCESSFUL_ISSUES_FILE, "r") as file:
        processed = {line.strip() for line in file}

    repo_count = 0
    total_repos = len(df_repos)

    for _, row in df_repos.iterrows():
        owner = row['owner']
        name = row['name']
        repo_name = f"{owner}/{name}"
        
        if repo_name in processed:
            repo_count += 1
            print(f"{repo_count}/{total_repos} - {repo_name} already has Issues saved, skipping...")
            continue
        
        print(f"\nTrying to fetch Issues {repo_count + 1}/{total_repos} repository: {repo_name}")
        repo_count += 1
        
        issues_data = None
        df_issues = None
        
        try:
            # 1. Coleta as Issues
            issues_data = fetch_issues(owner, name)
            
            if issues_data:
                df_issues = pd.DataFrame(issues_data)
                
                # 2. Converte as datas para o formato do Excel (Removida a mergedAt)
                date_cols = ["createdAt", "updatedAt", "closedAt"]
                for col in date_cols:
                    if col in df_issues.columns:
                        df_issues[col] = pd.to_datetime(df_issues[col], errors="coerce", utc=True).dt.tz_convert(None)
                
                # 3. Limpa caracteres inválidos
                df_issues = df_issues.map(clean_excel_string)
                
                # 4. Cria a pasta e salva
                repo_dir_name = f"{owner}_{name}"
                complete_repo_dir = os.path.join(REPOS_DIR, repo_dir_name)
                os.makedirs(complete_repo_dir, exist_ok=True)
                
                excel_path = os.path.join(complete_repo_dir, f"{repo_dir_name}_issues.xlsx")
                df_issues.to_excel(excel_path, index=False)
                print(f"Salvo: {excel_path}")
            
            # Registra sucesso apenas se todo o processo do 'try' der certo
            with open(SUCCESSFUL_ISSUES_FILE, "a") as file:
                file.write(f"{repo_name}\n")

        except Exception as e:
            print("Error:", e)

        finally:
            # Força a limpeza de memória, útil se df_issues ficar muito grande
            if issues_data is not None:
                del issues_data
            if df_issues is not None:
                del df_issues
            
            import gc
            gc.collect()

    print("Processamento concluído!")


if __name__ == "__main__":
    main()
