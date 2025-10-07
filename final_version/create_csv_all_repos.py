import requests
import csv
import os

TOKEN = ""
HEADERS = {"Authorization": f"Bearer {TOKEN}"}
URL = "https://api.github.com/graphql"

QUERY = """
query($cursor: String) {
    search(query: "stars:>=5000 fork:false created:>=2016-03-01 is:public", type: REPOSITORY, first: 50, after: $cursor) {
        pageInfo {
            hasNextPage
            endCursor
        }
        nodes {
            ... on Repository {
                id
                nameWithOwner
                defaultBranchRef {
                    target {
                        ... on Commit {
                            history {
                                totalCount
                            }
                        }
                    }
                }
                forkCount
                primaryLanguage {
                    name
                }
                stargazerCount
                createdAt
                pushedAt
                updatedAt
                issues {
                    totalCount
                }
                pullRequests {
                    totalCount
                }
                hasWikiEnabled
            }
        }
    }
}
"""

def get_repos():
    repos = []
    cursor = None
    page_count = 0
    max_pages = 1000000
    
    while page_count < max_pages:
        variables = {"cursor": cursor}
        
        print(f"Processando página {page_count + 1}...")
        response = requests.post(URL, json={"query": QUERY, "variables": variables}, headers=HEADERS, timeout=60)
        
        # Verifica headers de rate limit do GitHub
        rate_limit_remaining = int(response.headers.get('x-ratelimit-remaining', 0))
        rate_limit_reset = response.headers.get('x-ratelimit-reset', 0)
        
        print(f"Rate limit restante: {rate_limit_remaining}")
        
        # Se restam poucos pontos, pausa até resetar (conforme documentação GitHub)
        if rate_limit_remaining < 100:
            import time
            reset_time = int(rate_limit_reset)
            current_time = int(time.time())
            sleep_time = max(0, reset_time - current_time + 10)
            print(f"Poucos pontos restantes. Pausando por {sleep_time} segundos...")
            time.sleep(sleep_time)
        
        data = response.json()
        
        if "errors" in data:
            print(f"GraphQL errors: {len(data['errors'])} erros encontrados")
            
            if "data" not in data or data["data"] is None:
                break
        
        search_results = data["data"]["search"]
        found_in_page = 0
        
        for repo in search_results["nodes"]:
            if repo is None:
                continue
                    
            commits = 0
            if repo.get("defaultBranchRef") and repo["defaultBranchRef"].get("target"):
                commits = repo["defaultBranchRef"]["target"]["history"]["totalCount"]
            
            total_prs = repo["pullRequests"]["totalCount"]
            total_issues = repo["issues"]["totalCount"]
            
            if commits >= 10000 and total_prs >= 1000 and total_issues >= 100:
                repo_data = {
                    "id": repo["id"],
                    "name": repo["nameWithOwner"],
                    "commits": commits,
                    "forks": repo["forkCount"],
                    "mainLanguage": repo["primaryLanguage"]["name"] if repo.get("primaryLanguage") else "",
                    "stargazers": repo["stargazerCount"],
                    "createdAt": repo["createdAt"],
                    "pushedAt": repo["pushedAt"],
                    "updatedAt": repo["updatedAt"],
                    "totalIssues": total_issues,
                    "totalPullRequests": total_prs,
                    "hasWiki": repo["hasWikiEnabled"]
                }
                repos.append(repo_data)
                found_in_page += 1
                print(f"✅ Encontrado: {repo['nameWithOwner']} (commits: {commits}, PRs: {total_prs})")
        
        print(f"Página {page_count + 1}: {found_in_page} repositórios válidos encontrados")
        
        if not search_results["pageInfo"]["hasNextPage"]:
            break
        cursor = search_results["pageInfo"]["endCursor"]
        page_count += 1
        
        # Pausa para respeitar rate limits (mínimo 1 segundo conforme documentação)
        import time
        time.sleep(2)  # 2 segundos para ser conservador
    
    return repos

def save_to_files(repos):
    repos_dir = os.getcwd() + "\\repos\\"
    os.makedirs(repos_dir, exist_ok=True)

    with open(repos_dir + "repos.csv", "w", newline="", encoding="utf-8") as csvfile:
        fieldnames = ["id", "name", "commits", "forks", "mainLanguage", 
                    "stargazers", "createdAt", "pushedAt", "updatedAt", "totalIssues", 
                    "totalPullRequests", "hasWiki"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        
        for repo in repos:
            writer.writerow(repo)

    with open(repos_dir + "repos.txt", "w", encoding="utf-8") as txtfile:
        for repo in repos:
            txtfile.write(repo["name"] + "\n")

def main():
    repos = get_repos()
    save_to_files(repos)
    print(f"Found {len(repos)} repositories matching criteria")

if __name__ == "__main__":
    main()