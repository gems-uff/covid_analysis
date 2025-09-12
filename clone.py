from git import Repo
import os

url = "https://github.com/"
dir = "/repos/"

repos = [
    "django/django",
    # "pytorch/pytorch",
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
    print(f"Cloning {repo_url} into {local_dir}")
    if os.path.exists(local_dir):
        print(f"Directory already exists: {local_dir}, skipping clone.")
    else:
        Repo.clone_from(repo_url, local_dir)
        print("Clone completed!")