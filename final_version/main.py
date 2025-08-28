import requests
import pandas as pd
import time

def run_query(api_url, headers, query, variables):
    response = requests.post(api_url, json={'query': query, 'variables': variables}, headers=headers)
    response.raise_for_status()
    
    if 'errors' in response.json():
        raise Exception(f"Erro na API GraphQL: {response.json()['errors']}")
    return response.json()

def main():
    token = ''
    headers = {'Authorization': f'token {token}'}
    api_url = 'https://api.github.com/graphql'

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
        "2018-2019": ("2018-01-01", "2019-12-31"),
        "2020-2021": ("2020-01-01", "2021-12-31"),
        "2023-2024": ("2023-01-01", "2024-12-31")
    }

    graphql_query = """
    query($searchQuery: String!, $cursor: String) {
      search(query: $searchQuery, type: ISSUE, first: 100, after: $cursor) {
        issueCount
        pageInfo {
          endCursor
          hasNextPage
        }
        nodes {
          ... on PullRequest {
            createdAt
            mergedAt
            author {
              login
            }
            additions
            deletions
          }
        }
      }
    }
    """

    all_pull_requests = []

    for repo_name in repos:
        for period_name, (start_date, end_date) in periods.items():
            print(f"\nColetando dados de '{repo_name}' para o período '{period_name}'...")

            search_query_string = f"repo:{repo_name} is:pr is:merged merged:{start_date}..{end_date}"
            
            has_next_page = True
            page_count = 0
            cursor = None

            while has_next_page:
                page_count += 1
                variables = {
                    "searchQuery": search_query_string,
                    "cursor": cursor
                }
                
                try:
                    result = run_query(api_url, headers, graphql_query, variables)
                    search_data = result['data']['search']
                    
                    page_nodes = []
                    for node in search_data['nodes']:
                        if node:
                            page_nodes.append(node)

                    for pr in page_nodes:
                        author = pr.get('author')
                        all_pull_requests.append({
                            'repository': repo_name,
                            'period': period_name,
                            'createdAt': pr.get('createdAt'),
                            'mergedAt': pr.get('mergedAt'),
                            'author': author.get('login') if author else 'N/A',
                            'additions': pr.get('additions'),
                            'deletions': pr.get('deletions')
                        })

                    has_next_page = search_data['pageInfo']['hasNextPage']
                    cursor = search_data['pageInfo']['endCursor']

                    print(f"  - Página {page_count} buscada. Total de PRs na busca: {search_data['issueCount']}")

                except Exception as e:
                    print(f"  - Ocorreu um erro: {e}")
                    time.sleep(5) 
                    break 

    for item in all_pull_requests:
        print(item)

    df = pd.DataFrame(all_pull_requests)
    df.to_csv("dados.csv", index=False)
    print("\n\nDados salvos em dados.csv")


if __name__ == "__main__":
    main()