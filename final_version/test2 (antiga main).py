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

    # Query para buscar commits e contribuidores
    commits_query = """
    query($owner: String!, $name: String!, $since: GitTimestamp, $until: GitTimestamp, $cursor: String) {
      repository(owner: $owner, name: $name) {
        defaultBranchRef {
          name
          target {
            ... on Commit {
              history(first: 100, after: $cursor, since: $since, until: $until) {
                totalCount
                pageInfo { hasNextPage endCursor }
                edges {
                  node {
                    oid
                    committedDate
                    pushedDate
                    additions
                    deletions
                    changedFiles
                    message
                    author { name email user { login } }
                    committer { name email user { login } }
                    messageHeadline
                  }
                }
              }
            }
          }
        }
      }
    }
    """

    all_pull_requests = []
    all_commits = []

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

    # Coletando commits e contribuidores
    print("\n=== Coletando commits e contribuidores ===")
    for repo_name in repos:
        for period_name, (start_date, end_date) in periods.items():
            print(f"\nColetando commits de '{repo_name}' para o período '{period_name}'...")

            owner, name = repo_name.split('/', 1)
            since_ts = f"{start_date}T00:00:00Z"
            until_ts = f"{end_date}T23:59:59Z"

            has_next_page = True
            page_count = 0
            cursor = None

            while has_next_page:
                page_count += 1
                variables = {
                    "owner": owner,
                    "name": name,
                    "since": since_ts,
                    "until": until_ts,
                    "cursor": cursor
                }

                try:
                    result = run_query(api_url, headers, commits_query, variables)
                    repo = result.get('data', {}).get('repository')
                    if not repo or not repo.get('defaultBranchRef'):
                        print("  - Branch padrão não encontrado; pulando este repositório.")
                        break

                    history = repo['defaultBranchRef']['target']['history']
                    page_nodes = [edge['node'] for edge in history.get('edges', []) if edge and edge.get('node')]

                    for commit in page_nodes:
                        author = commit.get('author') or {}
                        committer = commit.get('committer') or {}
                        author_login = (author.get('user') or {}).get('login')
                        committer_login = (committer.get('user') or {}).get('login')

                        contributors = []
                        if author_login:
                            contributors.append(author_login)
                        if committer_login and committer_login not in contributors:
                            contributors.append(committer_login)

                        message = commit.get('message') or ''
                        # Parse co-authors from commit message trailers
                        co_author_names = []
                        co_author_emails = []
                        import re
                        pattern = re.compile(r"^Co-authored-by:\s*(.+?)\s*<([^>]+)>\s*$", re.IGNORECASE | re.MULTILINE)
                        for name_match, email in pattern.findall(message):
                            co_author_names.append(name_match.strip())
                            co_author_emails.append(email.strip())

                        all_commits.append({
                            'repository': repo_name,
                            'period': period_name,
                            'oid': commit.get('oid'),
                            'committedDate': commit.get('committedDate'),
                            'author_login': author_login or '',
                            'author_name': author.get('name') or '',
                            'committer_login': committer_login or '',
                            'committer_name': committer.get('name') or '',
                            'contributors': ';'.join(contributors),
                            'coAuthors': ';'.join(co_author_names),
                            'coAuthorEmails': ';'.join(co_author_emails),
                            'additions': commit.get('additions'),
                            'deletions': commit.get('deletions'),
                            'changedFiles': commit.get('changedFiles'),
                            'messageHeadline': commit.get('messageHeadline') or ''
                        })

                    has_next_page = history['pageInfo']['hasNextPage']
                    cursor = history['pageInfo']['endCursor']

                    print(f"  - Página {page_count} buscada. Commits até agora: {len(all_commits)}")

                except Exception as e:
                    print(f"  - Erro ao buscar commits: {e}")
                    time.sleep(5)
                    break

    print(f"\n=== Resumo dos dados coletados ===")
    print(f"Pull Requests coletados: {len(all_pull_requests)}")
    print(f"Commits coletados: {len(all_commits)}")

    # Salvando dados dos PRs
    if all_pull_requests:
        df_prs = pd.DataFrame(all_pull_requests)
        df_prs.to_csv("dados_prs.csv", index=False)
        print("Dados dos PRs salvos em dados_prs.csv")

    # Salvando dados dos commits
    if all_commits:
        df_commits = pd.DataFrame(all_commits)
        df_commits.to_csv("dados_commits.csv", index=False)
        print("Dados dos commits salvos em dados_commits.csv")

    # Exibindo alguns exemplos
    if all_pull_requests:
        print(f"\nPrimeiros 3 PRs:")
        for item in all_pull_requests[:3]:
            print(f"  {item}")

    if all_commits:
        print(f"\nPrimeiros 3 commits:")
        for item in all_commits[:3]:
            print(f"  {item}")


if __name__ == "__main__":
    main()