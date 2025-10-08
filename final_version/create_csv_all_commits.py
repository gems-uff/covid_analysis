import os
import csv
from git import Repo



def get_all_repos(repo_dir):
    return [d for d in os.listdir(repo_dir) if os.path.isdir(os.path.join(repo_dir, d))]

def extract_commits(repo_path, repo_name):
    repo = Repo(repo_path)
    commits_data = []
    for commit in repo.iter_commits('--all'):
        commit_date = commit.committed_datetime.isoformat()
        author_email = commit.author.email if commit.author and commit.author.email else ''
        author_name = commit.author.name if commit.author and commit.author.name else ''
        is_merge = 1 if len(commit.parents) > 1 else 0
        commits_data.append([
            repo_name,
            commit_date,
            author_email,
            author_name,
            is_merge
        ])

    return commits_data

def main():
    repo_dir = '\\repos\\'
    local_dir = os.getcwd() + repo_dir

    repos = get_all_repos(local_dir)
    all_commits = []
    for repo_name in repos:
        print(f"Extraindo commits de {repo_name}...")
        repo_path = os.path.join(local_dir, repo_name)
        commits = extract_commits(repo_path, repo_name)
        all_commits.extend(commits)
        print(f"Commits extraídos: {len(commits)}")
        print("-" * 40)

    with open('all_commits.csv', 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['repository', 'commit_date', 'author_email', 'author_name', 'is_merge'])
        repos = []
        for row in all_commits:
            writer.writerow(row)
            if row[0] not in repos:
                print(f"Commits de {row[0]} inseridos no CSV")
                repos.append(row[0])

if __name__ == "__main__":
    main()