import os
import shutil
import subprocess
import csv

def count_commits_and_authors(repo_path):
    """Count total commits and unique authors in a git repository"""
    try:
        os.chdir(repo_path)
        
        commit_count = subprocess.check_output(
            ['git', 'rev-list', '--all', '--count'],
            stderr=subprocess.DEVNULL
        ).decode().strip()
        commit_count = int(commit_count)
        
        authors = subprocess.check_output(
            ['git', 'log', '--all', '--format=%ae'],
            stderr=subprocess.DEVNULL
        ).decode().strip().split('\n')
        unique_authors = len(set(authors))
        
        return commit_count, unique_authors
    except:
        return 0, 0

def on_rm_error(func, path, exc_info):
    import stat
    os.chmod(path, stat.S_IWRITE)
    func(path)

def filter_repositories():
    """Filter repositories based on commit count and author count"""
    repos_dir = "repos"
    valid_repos = []
    
    if not os.path.exists(repos_dir):
        print("Repos directory not found")
        return
    
    local_dir = os.getcwd()
    
    for repo_name in os.listdir(repos_dir):
        repo_path = os.path.join(repos_dir, repo_name)
        
        if os.path.isdir(repo_path):
            print(f"Checking {repo_name}...")
            commits, authors = count_commits_and_authors(repo_path)
            
            os.chdir(local_dir)
            
            if commits >= 10000 and authors >= 10:
                print(f"  ✓ Keeping {repo_name} ({commits} commits, {authors} authors)")
                valid_repos.append(repo_name)
            else:
                print(f"  ✗ Removing {repo_name} ({commits} commits, {authors} authors)")
                shutil.rmtree(repo_path, onerror=on_rm_error)
    

    if os.path.exists(local_dir + "repos.txt"):
        with open(local_dir + "repos.txt", "w") as f:
            for repo in valid_repos:
                f.write(f"{repo}\n")

    if os.path.exists(local_dir + "repos.csv"):
        existing_data = []
        with open(local_dir + "repos.csv", "r", newline='') as f:
            reader = csv.reader(f)
            header = next(reader, None)
            for row in reader:
                if row and len(row) > 1 and row[1] in valid_repos:
                    existing_data.append(row)
        
        with open("repos.csv", "w", newline='') as f:
            writer = csv.writer(f)
            if header:
                writer.writerow(header)
            writer.writerows(existing_data)
    
    print(f"\nFiltering complete. {len(valid_repos)} repositories kept.")

if __name__ == "__main__":
    filter_repositories()