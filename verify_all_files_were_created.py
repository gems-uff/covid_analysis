import os
from utils import REPOS_DIR, SAMPLE_SIZE

def verify_if_all_files_exist():
    with os.scandir(REPOS_DIR) as itens:
        i = 0
        for item in itens:
            if item.is_dir():
                folder = item.name
                try:
                    path = os.path.join(REPOS_DIR, folder)
                    commits = os.path.join(path, folder + "_commits.xlsx")
                    prs = os.path.join(path, folder + "_prs.xlsx")
                    issues = os.path.join(path, folder + "_issues.xlsx")
                    f = open(commits, 'r')
                    f.close()

                    f = open(prs, 'r')
                    f.close()

                    f = open(issues, 'r')
                    f.close()

                    i += 1
                except:
                    print(f"Erro na pasta: {folder}")
                    break
                
        if i == SAMPLE_SIZE:
            print('Todos os arquivos foram criados')


def main():
    verify_if_all_files_exist()


if "__main__":
    main()