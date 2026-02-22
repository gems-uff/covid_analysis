import pandas as pd
import numpy as np

from utils import RESOURCES_DIR

def main():
    df = pd.read_csv(f"{RESOURCES_DIR}/all_commits.csv")

    df['author_email'] = df['author_email'].astype(str).replace(r'^\s*$', np.nan, regex=True)
    df['author_email'] = df['author_email'].replace('nan', np.nan)

    df['author_identifier'] = df['author_email'].fillna(df['author_name'])
    autores = df.groupby('repository')['author_identifier'].nunique()
    
    with open(f"{RESOURCES_DIR}/num_total_autores.txt", "w") as f:
        for repo, num_autores in autores.items():
            f.write(f"Numero total de autores no repositorio {repo}: {num_autores}\n")

    print("Resultados salvos em 'resources/num_total_autores.txt'")

if __name__ == "__main__":
    main()