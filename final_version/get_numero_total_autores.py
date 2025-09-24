import pandas as pd
import numpy as np

df = pd.read_csv("test.csv")

df['author_login'] = df['author_login'].astype(str).replace(r'^\s*$', np.nan, regex=True)
df['author_login'] = df['author_login'].replace('nan', np.nan)

df['author_identifier'] = df['author_login'].fillna(df['author_name'])
autores_por_repo = df.groupby('repository')['author_identifier'].nunique()

with open("num_total_autores.txt", "w") as f:
    for repo, num_autores in autores_por_repo.items():
        f.write(f"Numero total de autores no repositorio {repo}: {num_autores}\n")