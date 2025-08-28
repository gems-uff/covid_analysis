import requests
import json

# Função para executar uma query GraphQL e lidar com a limitação de taxa
def run_query(api_url, headers, query, variables):
    
    response = requests.post(api_url, json={'query': query, 'variables': variables}, headers=headers)
    response.raise_for_status()

    # Verifica se há erros retornados pela API GraphQL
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
        "2018-2019": ("2018-01-01T00:00:00Z", "2019-12-31T23:59:59Z"),
        "2020-2021": ("2020-01-01T00:00:00Z", "2021-12-31T23:59:59Z"),
        "2023-2024": ("2023-01-01T00:00:00Z", "2024-12-31T23:59:59Z")
    }

    for item in repos:
        print(f"\nColetando dados do repositório: {item}")
        payload = f'''
        {{
          repository(owner: "{item.split('/')[0]}", name: "{item.split('/')[1]}") {{
            pullRequests(first: 100, states: MERGED, orderBy: {{field: CREATED_AT, direction: ASC}}) {{
              nodes {{
                createdAt
                mergedAt
                author {{
                  login
                }}
              }}
              pageInfo {{
                endCursor
                hasNextPage
              }}
            }}
          }}
        }}
        '''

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
                }
              }
            }
          }
          """
        
        response = run_query(api_url, headers, payload, {})

        print("\nResposta da API:")
        print(json.dumps(response.json(), indent=2))


if __name__ == "__main__":
    main()