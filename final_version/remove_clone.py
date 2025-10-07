import os
import shutil

def main():
    url = "https://github.com/"
    dir = "/repos/"

    # repos = [
    #     "django/django",
    #     "facebook/react",
    #     "vercel/next.js",
    #     "spring-projects/spring-boot",
    #     "jesseduffield/lazygit",
    #     "microsoft/vscode",
    #     "kubernetes/kubernetes",
    #     "tensorflow/tensorflow"
    # ]
    repos = []

    local_dir = os.getcwd() + dir
    filename = local_dir + "repos.txt"
    with open(filename, "r") as f:
        for repo in f:
            repos.append(repo.strip())

    for repo in repos:
        local_dir = dir + repo
        repo_path = os.getcwd() + local_dir
        if os.path.exists(repo_path):
            print(f"Removing repository at: {repo_path}")
            shutil.rmtree(repo_path, onerror=on_rm_error)
            print("Repository removed successfully!")
        else:
            print(f"Directory not found: {repo_path}")


def on_rm_error(func, path, exc_info):
    import stat
    os.chmod(path, stat.S_IWRITE)
    func(path)

if __name__ == "__main__":
    main()