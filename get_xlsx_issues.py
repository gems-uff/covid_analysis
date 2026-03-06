import requests
import csv
import os
import time

from utils import GITHUB_TOKEN, GITHUB_GRAPHQL_URL

HEADERS = {"Authorization": f"Bearer {GITHUB_TOKEN}"}

ISSUES_QUERY = """
query($cursor: String, $owner: String!, $name: String!) {
  repository(owner: $owner, name: $name) {
    issues(first: 100, after: $cursor, states: [OPEN, CLOSED]) {
      pageInfo {
        hasNextPage
        endCursor
      }
      nodes {
        number
        title
        body
        state
        createdAt
        closedAt
        author {
          login
        }
        labels(first: 10) {
          nodes {
            name
          }
        }
      }
    }
  }
}
"""


def get_issues_from_repo(owner, repo_name):
    issues = []
    cursor = None
    
    while True:
        variables = {
            "cursor": cursor,
            "owner": owner,
            "name": repo_name
        }
        
        print(f"Coletando issues (cursor: {cursor[:10] + '...' if cursor else 'início'})")
        response = requests.post(GITHUB_GRAPHQL_URL, json={"query": ISSUES_QUERY, "variables": variables}, headers=HEADERS, timeout=60)
        
        rate_limit_remaining = int(response.headers.get('x-ratelimit-remaining', 0))
        print(f"Rate limit restante: {rate_limit_remaining}")
        
        if rate_limit_remaining < 100:
            reset_time = int(response.headers.get('x-ratelimit-reset', 0))
            current_time = int(time.time())
            sleep_time = max(0, reset_time - current_time + 10)
            print(f"Pausando por {sleep_time} segundos...")
            time.sleep(sleep_time)
        
        data = response.json()
        
        if "errors" in data:
            print(f"Erro GraphQL: {data['errors']}")
            break
            
        if "data" not in data or not data["data"]["repository"]:
            print(f"Repositório não encontrado: {owner}/{repo_name}")
            break
        
        issues_data = data["data"]["repository"]["issues"]
        found_in_page = 0
        
        for issue in issues_data["nodes"]:
            if issue is None:
                continue
                
            labels = [label["name"] for label in issue["labels"]["nodes"]] if issue["labels"]["nodes"] else []
            
            issue_data = {
                "repository": f"{owner}/{repo_name}",
                "issue_number": issue["number"],
                "title": issue["title"] or "",
                "body": (issue["body"] or "")[:1000],
                "state": issue["state"],
                "created_at": issue["createdAt"],
                "closed_at": issue["closedAt"] or "",
                "author": issue["author"]["login"] if issue["author"] else "",
                "labels": ",".join(labels)
            }
            
            issues.append(issue_data)
            found_in_page += 1
        
        print(f"  {found_in_page} issues coletadas nesta página")
        
        if not issues_data["pageInfo"]["hasNextPage"]:
            break
        cursor = issues_data["pageInfo"]["endCursor"]
        
        time.sleep(0.5)
    
    return issues


def main():
    repos_txt_path = os.getcwd() + "\\repos\\repos.txt"
    
    if not os.path.exists(repos_txt_path):
        print(f"Arquivo {repos_txt_path} não encontrado!")
        return
    
    print("Lendo lista de repositórios...")
    with open(repos_txt_path, "r", encoding="utf-8") as f:
        repo_names = [line.strip() for line in f if line.strip()]
    
    print(f"Encontrados {len(repo_names)} repositórios para coletar issues")
    
    all_issues = []
    
    for i, repo_full_name in enumerate(repo_names, 1):
        print(f"\n[{i}/{len(repo_names)}] Coletando issues de: {repo_full_name}")
        
        owner, repo_name = repo_full_name.split("/")
        issues = get_issues_from_repo(owner, repo_name)
        all_issues.extend(issues)
        
        print(f"Total de issues coletadas: {len(issues)}")
        print("-" * 60)
    
    print(f"\nSalvando {len(all_issues)} issues no arquivo CSV...")
    
    with open("all_issues.csv", "w", newline="", encoding="utf-8") as csvfile:
        fieldnames = ["repository", "issue_number", "title", "body", "state", 
                     "created_at", "closed_at", "author", "labels"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        
        for issue in all_issues:
            writer.writerow(issue)
    
    print(f"Coleta de issues finalizada!")
    print(f"{len(all_issues)} issues coletadas de {len(repo_names)} repositórios")
    print(f"Dados salvos em: all_issues.csv")


if __name__ == "__main__":
    main()