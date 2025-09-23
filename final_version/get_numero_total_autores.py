import pandas as pd

df = pd.read_csv("test.csv")

repos = [
        "django/django",
        "facebook/react",
        "vercel/next.js",
        "spring-projects/spring-boot",
        "jesseduffield/lazygit",
        "microsoft/vscode",
        "kubernetes/kubernetes",
        "tensorflow/tensorflow",
    ]

with open("num_total_autores.txt", "w") as f:
    i = 0
    repo_index = 0
    tam_csv = df.shape[0]
    while i < tam_csv:
        linha = df.iloc[i]
        repo = linha['repository']
        lista_autores = []
        linhas_por_repositorio = len(df.loc[df['repository'] == repo].values)
        index_por_repositorio = 0
        while index_por_repositorio < linhas_por_repositorio:
            linha = df.iloc[i]
            repo = linha['repository']
            print(f"Processando linha: {i + 1} de {tam_csv}\nProcessando linha {index_por_repositorio + 1} do repositório {repo} de um total de {linhas_por_repositorio}\n")
            autor = {'login': linha['author_login'], 'nome': linha['author_name']}

            autor_ja_existe = False
            for item in lista_autores:
                if autor['login'] == item['login']:
                    autor_ja_existe = True
                    break
                elif autor['nome'] == item['nome']:
                    autor_ja_existe = True
                    break
            
            if not autor_ja_existe:
                print(f"Adicionando autor: {autor['login']} - {autor['nome']}")
                lista_autores.append(autor)
            
            print("-" * 40)
            i += 1
            index_por_repositorio += 1
            
        f.write(f"Numero total de autores no repositorio {repo}: {len(lista_autores)}\n")

    f.close()