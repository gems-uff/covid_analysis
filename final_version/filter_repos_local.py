import os
import shutil
import subprocess
import csv

from git import Repo

def count_commits_and_authors(repo_path):
    original_cwd = os.getcwd()
    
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
    
    os.chdir(original_cwd)
    return commit_count, unique_authors

def on_rm_error(func, path, exc_info):
    import stat
    os.chmod(path, stat.S_IWRITE)
    func(path)

def main():
    dir = "\\repos\\"
    local_dir = os.getcwd() + dir
    repos_txt_path = local_dir + "repos.txt"
    repos_csv_path = local_dir + "repos.csv"

    if not os.path.exists(repos_txt_path):
        print(f"Arquivo {repos_txt_path} não encontrado!")
        return
    
    print("Lendo lista de repositórios...")
    with open(repos_txt_path, "r", encoding="utf-8") as f:
        repo_names = [line.strip() for line in f if line.strip()]
    
    print(f"Encontrados {len(repo_names)} repositórios para processar")
    
    valid_repos = []
    original_cwd = os.getcwd()
    
    for i, repo_name in enumerate(repo_names, 1):
        print(f"\n[{i}/{len(repo_names)}] Processando: {repo_name}")

        repo_local_path = os.path.join(local_dir, repo_name.split("/")[1])
        repo_url = f"https://github.com/{repo_name}.git"
        
        if os.path.exists(repo_local_path):
            print(f"  Repositório já existe: {repo_local_path}")
        else:
            print(f"  Clonando {repo_url}")
            Repo.clone_from(repo_url, repo_local_path)
            print("  Clone concluído!")
        
        print(f"  Verificando critérios...")
        commits, authors = count_commits_and_authors(repo_local_path)
        
        os.chdir(original_cwd)
        
        if commits >= 10000 and authors >= 100:
            print(f"  MANTIDO: {repo_name} ({commits:,} commits, {authors} autores)")
            valid_repos.append(repo_name)
        else:
            print(f"  REMOVIDO: {repo_name} ({commits:,} commits, {authors} autores)")
            if os.path.exists(repo_local_path):
                shutil.rmtree(repo_local_path, onerror=on_rm_error)
                print(f"  Repositório removido: {repo_local_path}")
    
    print(f"\nSalvando {len(valid_repos)} repositórios válidos...")
    with open(repos_txt_path, "w", encoding="utf-8") as f:
        for repo in valid_repos:
            f.write(f"{repo}\n")
    
    if os.path.exists(repos_csv_path):
        print("Atualizando repos.csv...")
        existing_data = []
        with open(repos_csv_path, "r", newline='', encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get("name") in valid_repos:
                    existing_data.append(row)
        
        if existing_data:
            with open(repos_csv_path, "w", newline='', encoding="utf-8") as f:
                fieldnames = existing_data[0].keys()
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(existing_data)
    
    print(f"\nFiltragem concluída!")
    print(f"   {len(valid_repos)} repositórios mantidos de {len(repo_names)} processados")
    print(f"   Repositórios válidos salvos em: {repos_txt_path}")
    if os.path.exists(repos_csv_path):
        print(f"   CSV atualizado: {repos_csv_path}")

if __name__ == "__main__":
    main()