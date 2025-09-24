from git import Repo
import os

def main():
    url = "https://github.com/"
    dir = "/repos/"

    repos = [
        "django/django",
        "facebook/react",
        "vercel/next.js",
        "spring-projects/spring-boot",
        "jesseduffield/lazygit",
        "microsoft/vscode",
        "kubernetes/kubernetes",
        "tensorflow/tensorflow"
        ]

    for repo in repos:
        local_dir = os.getcwd() + dir + repo.split('/')[1]
        repo_url = url + repo + ".git"
        print(f"- Clonando {repo_url} para {local_dir}")
        if os.path.exists(local_dir):
            print(f"Diretório já existe: {local_dir}, pulando clone.")
        else:
            Repo.clone_from(repo_url, local_dir)
            print("Clone concluído!")
        print()

if __name__ == "__main__":
    main()