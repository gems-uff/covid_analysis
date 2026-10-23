import os
import shutil
from git import Repo
import pandas as pd
import re
import time

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # raiz do repositorio, para importar src

from src.utils import FILTERED_BY_AUTHORS_FILE, FILTERED_BY_SAMPLE_SIZE_FILE, GITHUB_URL, REPOS_DIR, SUCCESSFUL_CLONES_FILE, save, load


def count_unique_authors(repo_path):
    unique_authors = set()
    repo = Repo(repo_path)

    for commit in repo.iter_commits('--all'):
        if commit.author and commit.author.email:
            unique_authors.add(commit.author.email)

    return len(unique_authors)


def clean_excel_string(value):
    if isinstance(value, str):
        return re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F]", "", value)
    return value


def extract_commits(repo_path, repo_name):
    repo = Repo(repo_path)
    rows = []

    commit_len = sum(1 for _ in repo.iter_commits('--all'))
    print(f"Total of {commit_len} commits")
    print_count = commit_len // 10
    commit_count = 0
    for commit in repo.iter_commits('--all'):
        stats = commit.stats.total if commit.stats else {}

        rows.append({
            # ===== Identificação =====
            "hash": commit.hexsha,
            "short_hash": commit.hexsha[:7],

            # ===== Mensagem =====
            "summary": commit.summary,
            "message": commit.message.strip(),
            "message_length": len(commit.message),

            # ===== Autor =====
            "author_name": commit.author.name if commit.author else None,
            "author_email": commit.author.email if commit.author else None,
            "author_date": commit.authored_datetime,
            "author_timestamp": commit.authored_date,
            "author_tz_offset": commit.author_tz_offset,

            # ===== Committer =====
            "committer_name": commit.committer.name if commit.committer else None,
            "committer_email": commit.committer.email if commit.committer else None,
            "commit_date": commit.committed_datetime,
            "commit_timestamp": commit.committed_date,
            "committer_tz_offset": commit.committer_tz_offset,

            # ===== Estrutura do commit =====
            "num_parents": len(commit.parents),
            "is_merge": len(commit.parents) > 1,

            # ===== Estatísticas globais =====
            "files_modified": stats.get("files", 0),
            "insertions": stats.get("insertions", 0),
            "deletions": stats.get("deletions", 0),
            "lines_changed": stats.get("lines", 0),
            "churn": stats.get("insertions", 0) + stats.get("deletions", 0),
        })
        commit_count += 1

        if commit_count % print_count == 0 or commit_count == commit_len:
            percent = (commit_count / commit_len) * 100
            print(f"Processed {commit_count}/{commit_len} ({percent:.1f}%) commits in {repo_name}...")

    return rows


def remove_dir(dir, retries=3, delay=1):
    if os.path.exists(dir):
       for i in range(retries):
            try:
                shutil.rmtree(dir, onerror=on_rm_error)
                break  # Se deu certo, sai do loop
            except Exception as e:
                if i == retries - 1:
                    print(f"Warning! It was not possible to delete {dir} after {retries} tries. Error: {e}")
                else:
                    time.sleep(delay)


def on_rm_error(func, path, exc_info):
    import stat
    os.chmod(path, stat.S_IWRITE)
    func(path)


def filter_by_authors(repos):
    # filtered_repos = FILTERED_BY_AUTHORS_FILE

    try:
        df = pd.read_excel(repos)
    except FileNotFoundError:
        print(f"File {repos} not found!")
        return

    with open(SUCCESSFUL_CLONES_FILE, "r") as file:
        processed = {line.strip() for line in file}
    
    # keep_rows = load(filtered_repos) if os.path.exists(filtered_repos) else dict()

    repo_count = 0
    for _, row in df.iterrows():
        repo_name = f"{row['owner']}/{row['name']}"
        
        if repo_name in processed:
            repo_count += 1
            print(f"{repo_name} already had commits saved in Excel, skipping...")
            continue
        
        repo_url = f"{GITHUB_URL}/{repo_name}.git"
        repo_dir = f"{row['owner']}_{row['name']}"
        complete_repo_dir = os.path.join(REPOS_DIR, repo_dir)
        clone_dir = os.path.join(complete_repo_dir, "clone")

        print(f"Trying to clone {repo_count}/{len(df)} repository: {repo_name}")
        repo_count += 1
        
        repo = None
        try:
            remove_dir(clone_dir)
            repo = Repo.clone_from(repo_url, clone_dir)
            num_authors = count_unique_authors(clone_dir)

            if num_authors >= 10:
                # keep_rows[repo_name] = row.to_dict()
                commits = extract_commits(clone_dir, repo_name)
                df_commits = pd.DataFrame(commits)

                date_cols = ["author_date", "commit_date"]
                ts_cols = ["author_timestamp", "commit_timestamp"]
                
                for col in date_cols:
                    df_commits[col] = pd.to_datetime(df_commits[col], errors="coerce", utc=True).dt.tz_convert(None)
                
                for col in ts_cols:
                    df_commits[col] = pd.to_datetime(df_commits[col], unit='s', errors="coerce", utc=True).dt.tz_convert(None)

                os.makedirs(complete_repo_dir, exist_ok=True)
                            
                df_commits = df_commits.map(clean_excel_string)
                df_commits.to_excel(f"{complete_repo_dir}/{repo_dir}_commits.xlsx", index=False)

            with open(SUCCESSFUL_CLONES_FILE, "a") as file:
                file.write(f"{repo_name}\n")

        except Exception as e:
            print("Error:", e)

        finally:
            if repo:
                repo.close()
                del repo
            import gc
            gc.collect()
            # save(keep_rows, filtered_repos)
            remove_dir(clone_dir)

    # print(f"{len(keep_rows)} filtered projects from {repos} saved to {filtered_repos}")


def main():
    os.makedirs(REPOS_DIR, exist_ok=True)
    
    filter_by_authors(FILTERED_BY_SAMPLE_SIZE_FILE)


if __name__ == "__main__":
    main()
