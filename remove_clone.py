import os
import shutil

url = "https://github.com/"
dir = "/repos/"

repos = [
        "django/django",
        "pytorch/pytorch",
        "facebook/react",
        "vercel/next.js",
        "spring-projects/spring-boot",
        "jesseduffield/lazygit",
        "microsoft/vscode",
        "kubernetes/kubernetes",
        "tensorflow/tensorflow"
    ]

for repo in repos:
    local_dir = dir + repo.split('/')[1]
    repo_path = os.getcwd() + local_dir
    if os.path.exists(repo_path):
        print(f"Removing repository at: {repo_path}")
        shutil.rmtree(repo_path)
        print("Repository removed successfully!")
    else:
        print(f"Directory not found: {repo_path}")
