import time
import requests
import csv
from typing import Dict, Any
import random

def fazer_requisicao_com_retry(api_url, headers, payload, max_tentativas=3):
    """Faz uma requisição com sistema de retry para erros 502"""
    for tentativa in range(max_tentativas):
        try:
            print(f"Fazendo requisição (tentativa {tentativa + 1}/{max_tentativas})...")
            
            response = requests.post(
                api_url,
                headers=headers,
                json=payload,
                timeout=30  # Timeout de 30 segundos
            )
            
            if response.status_code == 200:
                return response
            elif response.status_code == 502:
                wait_time = (2 ** tentativa) * 3 + random.uniform(1, 3)  # 3, 6, 12 segundos + jitter
                print(f"Erro 502 (Bad Gateway) - Tentativa {tentativa + 1}. Aguardando {wait_time:.1f}s...")
                time.sleep(wait_time)
            elif response.status_code == 403:
                print(f"Rate limit atingido. Aguardando 60 segundos...")
                time.sleep(60)
            else:
                print(f"Erro na API: {response.status_code} - {response.text[:200]}...")
                return response
                
        except requests.exceptions.Timeout:
            wait_time = (2 ** tentativa) * 2
            print(f"Timeout na requisição (tentativa {tentativa + 1}). Aguardando {wait_time}s...")
            time.sleep(wait_time)
        except requests.exceptions.RequestException as e:
            wait_time = (2 ** tentativa) * 2
            print(f"Erro de conexão (tentativa {tentativa + 1}): {e}")
            if tentativa < max_tentativas - 1:
                print(f"Aguardando {wait_time}s...")
                time.sleep(wait_time)
    
    print("Todas as tentativas falharam")
    return None

def main():
    token = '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'
    headers = {'Authorization': f'token {token}'}
    api_url = 'https://api.github.com/graphql'

    repos = [
        "django/django",
        "facebook/react",
        "vercel/next.js",
        "spring-projects/spring-boot",
        "jesseduffield/lazygit",
        "microsoft/vscode",
        "kubernetes/kubernetes",
        "tensorflow/tensorflow"
        ]
    
    graphql_query = """
        query GetPullRequests($owner: String!, $repo: String!, $cursor: String) {
        repository(owner: $owner, name: $repo) {
            pullRequests(first: 100, after: $cursor, orderBy: {field: CREATED_AT, direction: DESC}) {
            totalCount
            edges {
                cursor
                node {
                number
                title
                author {
                    login
                }
                createdAt
                closedAt
                mergeCommit {
                    oid
                }
                additions
                deletions
                changedFiles
                url
                state
                merged
                mergedAt
                }
            }
            pageInfo {
                startCursor
                endCursor
                hasNextPage
            }
            }
        }
        }
        """

    all_prs = []
    for repo in repos:
        print(f"Buscando PRs do repositório: {repo}")
        cursor = None
        has_next_page = True
        pr_count = 0
        prs_coletados = 0
        while has_next_page:
            owner, name = repo.split('/')
            
            variables: Dict[str, Any] = {
                "owner": owner,
                "repo": name,
                "cursor": cursor
            }
            
            payload: Dict[str, Any] = {
                "query": graphql_query,
                "variables": variables
            }

            response = fazer_requisicao_com_retry(api_url, headers, payload)
            
            if response is None:
                print("Falha em todas as tentativas de requisição. Interrompendo...")
                break
                
            if response.status_code != 200:
                print(f"Erro na API: {response.status_code} - {response.text[:200]}...")
                break
                
            data = response.json()
            
            if "errors" in data:
                print(f"Erro GraphQL: {data['errors']}")
                break

            pr_data = data["data"]["repository"]["pullRequests"]
            page_info = pr_data["pageInfo"]

            if pr_count == 0:
                pr_count = pr_data.get("totalCount", 0)
                print(f"Total de Pull Requests a serem buscados: {pr_count}")
                
            for edge in pr_data["edges"]:
                pr_node = edge["node"]
                pr_node["repository"] = repo
                all_prs.append(pr_node)
                prs_coletados += 1

            cursor = page_info["endCursor"]
            has_next_page = page_info["hasNextPage"]
            
            print(f"PRs buscados: {prs_coletados} / {pr_count}")
            
            if has_next_page:
                # Sleep mais conservador para evitar rate limiting
                sleep_time = 2 + random.uniform(0.5, 1.5)  # Entre 2.5 e 3.5 segundos
                print(f"Aguardando {sleep_time:.1f}s antes da próxima requisição...")
                time.sleep(sleep_time)
    
    with open('all_prs.csv', 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['repository', 'number', 'title', 'author_login', 'state', 'opened_at', 'closed_at',
                         'merged_at', 'merged', 'mergeCommit', 'additions', 'deletions', 'changedFiles'])
        for pr in all_prs:
            author_login = pr.get('author', {}).get('login') if pr.get('author') else None
            merge_commit = pr.get('mergeCommit', {}).get('oid') if pr.get('mergeCommit') else None
            
            writer.writerow([
                pr.get('repository'),
                pr.get('number'),
                pr.get('title'),
                author_login,
                pr.get('state'),
                pr.get('createdAt'),
                pr.get('closedAt'),
                pr.get('mergedAt'),
                pr.get('merged'),
                merge_commit,
                pr.get('additions'),
                pr.get('deletions'),
                pr.get('changedFiles')
            ])


if __name__ == "__main__":
    main()


    