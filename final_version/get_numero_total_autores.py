import pandas as pd
import numpy as np

def main():
    df = pd.read_csv("all_commits.csv")

    df['author_email'] = df['author_email'].astype(str).replace(r'^\s*$', np.nan, regex=True)
    df['author_email'] = df['author_email'].replace('nan', np.nan)

    df['author_identifier'] = df['author_email'].fillna(df['author_name'])
    autores = df.groupby('repository')['author_identifier'].nunique()
    
    with open("num_total_autores.txt", "w") as f:
        for repo, num_autores in autores.items():
            f.write(f"Numero total de autores no repositorio {repo}: {num_autores}\n")

    print("Resultados salvos em 'num_total_autores.txt'")

if __name__ == "__main__":
    main()