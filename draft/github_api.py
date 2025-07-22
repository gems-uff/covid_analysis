
import requests
import pandas as pd

class GitHubAPI:
    """
    Classe para interagir com a API v4 do GitHub (GraphQL).
    """
    def __init__(self, token):
        """
        Inicializa a API com o token de acesso.
        """
        self.api_url = "https://api.github.com/graphql"
        self.headers = {"Authorization": f"bearer {token}"}

    def _run_query(self, query):
        """
        Executa uma query GraphQL e retorna o resultado em JSON.
        """
        response = requests.post(self.api_url, json={'query': query}, headers=self.headers)
        response.raise_for_status()  # Lança exceção para erros HTTP
        return response.json()

    def get_repository_data(self, owner, name, periods):
        """
        Coleta dados de pull requests para um repositório em diferentes períodos.
        """
        repo_data = {"pull_requests": []}

        for period_name, (start_date, end_date) in periods.items():
            print(f"Coletando dados para o período: {period_name}")
            has_next_page = True
            cursor = None

            while has_next_page:
                query = self._build_query(owner, name, start_date, end_date, cursor)
                try:
                    result = self._run_query(query)
                    if "errors" in result:
                        print(f"Erro na query do GraphQL: {result['errors']}")
                        break

                    pr_data = result.get("data", {}).get("repository", {}).get("pullRequests", {})
                    repo_data["pull_requests"].extend(pr_data.get("nodes", []))

                    page_info = pr_data.get("pageInfo", {})
                    has_next_page = page_info.get("hasNextPage", False)
                    cursor = page_info.get("endCursor")

                except requests.exceptions.RequestException as e:
                    print(f"Erro ao conectar com a API do GitHub: {e}")
                    has_next_page = False

        return repo_data

    def _build_query(self, owner, name, start_date, end_date, cursor=None):
        """
        Constrói a query GraphQL para buscar pull requests merged.
        """
        after_clause = f', after: "{cursor}"' if cursor else ""
        query = f'''
        {{
          repository(owner: "{owner}", name: "{name}") {{
            pullRequests(first: 100, states: MERGED, orderBy: {{field: CREATED_AT, direction: ASC}}{after_clause}) {{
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
        # A API v4 não permite filtrar por data de merge diretamente na busca principal.
        # A filtragem será feita posteriormente na fase de análise.
        return query
