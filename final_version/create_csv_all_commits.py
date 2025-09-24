import os
import csv
from git import Repo

repo_dir = 'repos'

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
    repos = get_all_repos(repo_dir)
    all_commits = []
    for repo_name in repos:
        repo_path = os.path.join(repo_dir, repo_name)
        commits = extract_commits(repo_path, repo_name)
        all_commits.extend(commits)
        print(f"Extracted {len(commits)} commits from {repo_name}")

    with open('all_commits.csv', 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['repository', 'commit_date', 'author_email', 'author_name', 'is_merge'])
        for row in all_commits:
            writer.writerow(row)
            print(f"Wrote commit from {row[0]} to CSV")

if __name__ == '__main__':
    main()