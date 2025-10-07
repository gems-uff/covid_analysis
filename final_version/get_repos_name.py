import os
import requests
import time

TOKEN = ""

headers = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

query = """
query($cursor: String) {
  search(query: "stars:>=5000 fork:false created:>=2016-03-01", type: REPOSITORY, first: 20, after: $cursor) {
    pageInfo {
      hasNextPage
      endCursor
    }
    nodes {
      ... on Repository {
        nameWithOwner
        stargazerCount
        defaultBranchRef {
          target {
            ... on Commit {
              history {
                totalCount
              }
            }
          }
        }
        pullRequests {
          totalCount
        }
        issues {
          totalCount
        }
      }
    }
  }
}
"""

def make_request(cursor=None):
    variables = {"cursor": cursor}
    try:
        response = requests.post(
            "https://api.github.com/graphql",
            headers=headers,
            json={"query": query, "variables": variables},
            timeout=30
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Erro na requisição HTTP: {e}")
        return {"errors": [{"message": str(e)}]}

valid_repos = []
cursor = None
has_next_page = True

print("Buscando repositórios...")

while has_next_page:
    response_data = make_request(cursor)
    
    if 'errors' in response_data:
        print(f"Erro na requisição: {response_data['errors']}")
        break
    
    if 'data' not in response_data or response_data['data'] is None:
        print("Resposta da API inválida")
        break
        
    search_result = response_data['data']['search']
    
    if search_result is None or 'nodes' not in search_result:
        print("Dados de busca inválidos")
        break
    
    for repo in search_result['nodes']:
        try:
            stars = repo['stargazerCount']
            prs = repo['pullRequests']['totalCount']
            issues = repo['issues']['totalCount']
            
            # Obter commits da branch principal via GraphQL
            commits = 0
            if repo.get('defaultBranchRef') and repo['defaultBranchRef'].get('target'):
                commits = repo['defaultBranchRef']['target']['history']['totalCount']
            
            # Aplicar todos os filtros
            if (stars >= 5000 and 
                prs >= 1000 and 
                issues >= 100 and
                commits >= 10000):
                
                valid_repos.append(repo['nameWithOwner'])
                print(f"✅ Encontrado: {repo['nameWithOwner']} (stars: {stars}, PRs: {prs}, issues: {issues}, commits: {commits})")
            else:
                print(f"❌ Rejeitado: {repo['nameWithOwner']} (stars: {stars}, PRs: {prs}, issues: {issues}, commits: {commits})")
                    
        except (KeyError, TypeError) as e:
            print(f"Erro ao processar repositório: {e}")
            continue
    
    page_info = search_result['pageInfo']
    has_next_page = page_info['hasNextPage']
    cursor = page_info['endCursor']
    
    print(f"Processados {len(search_result['nodes'])} repositórios nesta página...")
    
    import time
    time.sleep(1)

local_dir = os.getcwd()
with open(local_dir + '/repos_test.txt', 'w', encoding='utf-8') as f:
    for repo in valid_repos:
        f.write(f"{repo}\n")

print(f"\nTotal de repositórios encontrados: {len(valid_repos)}")
print("Resultados salvos em repos.txt")