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
                name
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
                homepageUrl
                stargazerCount
                createdAt
                pushedAt
                updatedAt
                issues {
                    totalCount
                }
                openIssues: issues(states: OPEN) {
                    totalCount
                }
                pullRequests {
                    totalCount
                }
                openPullRequests: pullRequests(states: OPEN) {
                    totalCount
                }
                hasWikiEnabled
                languages(first: 5) {
                    nodes {
                        name
                    }
                }
                repositoryTopics(first: 5) {
                    nodes {
                        topic {
                            name
                        }
                    }
                }
            }
        }
    }
}
"""

def get_repos():
        repos = []
        cursor = None
        page_count = 0
        max_pages = 650
        
        while page_count < max_pages:
                variables = {"cursor": cursor}
                
                try:
                        print(f"Processando página {page_count + 1}...")
                        response = requests.post(URL, json={"query": QUERY, "variables": variables}, headers=HEADERS, timeout=30)
                        data = response.json()
                        
                        if "errors" in data:
                                print(f"GraphQL errors: {len(data['errors'])} erros encontrados")
                                # Continue mesmo com alguns erros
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
                                        languages = [lang["name"] for lang in repo.get("languages", {}).get("nodes", [])]
                                        topics = [topic["topic"]["name"] for topic in repo.get("repositoryTopics", {}).get("nodes", [])]
                                        
                                        repo_data = {
                                                "id": repo["id"],
                                                "name": repo["name"],
                                                "nameWithOwner": repo["nameWithOwner"],
                                                "commits": commits,
                                                "forks": repo["forkCount"],
                                                "mainLanguage": repo["primaryLanguage"]["name"] if repo.get("primaryLanguage") else "",
                                                "homepage": repo.get("homepageUrl", "") or "",
                                                "stargazers": repo["stargazerCount"],
                                                "createdAt": repo["createdAt"],
                                                "pushedAt": repo["pushedAt"],
                                                "updatedAt": repo["updatedAt"],
                                                "totalIssues": total_issues,
                                                "openIssues": repo["openIssues"]["totalCount"],
                                                "totalPullRequests": total_prs,
                                                "openPullRequests": repo["openPullRequests"]["totalCount"],
                                                "hasWiki": repo["hasWikiEnabled"],
                                                "languages": ",".join(languages),
                                                "topics": ",".join(topics)
                                        }
                                        repos.append(repo_data)
                                        found_in_page += 1
                                        print(f"✅ Encontrado: {repo['nameWithOwner']} (commits: {commits}, PRs: {total_prs})")
                        
                        print(f"Página {page_count + 1}: {found_in_page} repositórios válidos encontrados")
                        
                        if not search_results["pageInfo"]["hasNextPage"]:
                                break
                        cursor = search_results["pageInfo"]["endCursor"]
                        page_count += 1
                        
                        import time
                        time.sleep(1)
                        
                except Exception as e:
                        print(f"Erro na página {page_count + 1}: {e}")
                        break
        
        return repos

def save_to_files(repos):
        local_dir = os.getcwd() + "/repos/"

        with open(local_dir + "repos.csv", "w", newline="", encoding="utf-8") as csvfile:
                fieldnames = ["id", "name", "commits", "forks", "mainLanguage", "homepage", 
                                         "stargazers", "createdAt", "pushedAt", "updatedAt", "totalIssues", 
                                         "openIssues", "totalPullRequests", "openPullRequests", "hasWiki", 
                                         "languages", "topics"]
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for repo in repos:
                        row = {k: v for k, v in repo.items() if k != "nameWithOwner"}
                        writer.writerow(row)

        with open(local_dir + "repos.txt", "w", encoding="utf-8") as txtfile:
                for repo in repos:
                        txtfile.write(repo["nameWithOwner"] + "\n")

def main():
        repos = get_repos()
        save_to_files(repos)
        print(f"Found {len(repos)} repositories matching criteria")

if __name__ == "__main__":
    main()