"""
Sorteia as amostras usadas para validar manualmente a classificacao de contas
automatizadas de count_bots_per_period.py.

Para cada tipo de artefato, considerando os tres periodos em conjunto, le
exatamente os mesmos arquivos e o mesmo recorte temporal de
count_bots_per_period.py, calcula o tamanho da amostra pela formula de Cochran
para populacoes finitas e sorteia os artefatos com uma semente fixa. Os tipos
seguem a forma como o autor e identificado:
    Commit -> commits (autor identificado pelo e-mail);
    PR     -> pull requests abertos ou integrados nos periodos, sem repeticao
              (autor identificado pelo login);
    Issue  -> issues criadas nos periodos, incluindo as de bug, sem repeticao
              (autor identificado pelo login).

Gera dois arquivos:
    BOT_VALIDATION_SAMPLE_FILE -> todos os artefatos sorteados, com a decisao
                                  do metodo (nao deve ser aberto antes da rotulacao);
    BOT_VALIDATION_LABELS_FILE -> uma linha por autor dentro de cada tipo de
                                  artefato, com os links dos artefatos sorteados e
                                  a coluna 'rotulo' vazia, para a rotulacao manual.
"""
import glob
import math
import os
import sys

import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # raiz do repositorio, para importar src

from src.utils import (
    BOTS_DIR,
    REPOS_DIR,
    FILTERED_BY_SAMPLE_SIZE_FILE,
    PRS_CREATEDAT_GROUPED_BY_MONTH_FILE,
    PRS_MERGEDAT_GROUPED_BY_MONTH_FILE,
    ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE,
    ISSUES_BUG_GROUPED_BY_MONTH_FILE,
    BOT_VALIDATION_SAMPLE_FILE,
    BOT_VALIDATION_LABELS_FILE
)
from src.bots.count_bots_per_period import PERIODS, load_bot_accounts, is_bot_login, is_bot_email

# Mesmos parametros da selecao do corpus: 90% de confianca e 10% de margem de erro
Z_SCORE = 1.645
MARGIN_OF_ERROR = 0.10
PROPORTION = 0.5
RANDOM_STATE = 12


def cochran_sample_size(population):
    """Tamanho da amostra pela formula de Cochran com correcao para populacao finita."""
    n0 = (Z_SCORE ** 2) * PROPORTION * (1 - PROPORTION) / (MARGIN_OF_ERROR ** 2)
    n = n0 / (1 + (n0 - 1) / population)
    return min(population, math.ceil(n))


def in_periods(dates):
    """Indica quais datas estao contidas em algum dos periodos analisados."""
    within = pd.Series(False, index=dates.index)
    for _, start, end in PERIODS:
        within |= (dates >= start) & (dates < end)
    return within


def load_repositories():
    """Relaciona o nome da pasta de cada repositorio (owner_name) com owner e name."""
    df_repos = pd.read_excel(FILTERED_BY_SAMPLE_SIZE_FILE)
    return {f"{row['owner']}_{row['name']}": (row['owner'], row['name']) for _, row in df_repos.iterrows()}


def load_grouped_file(path, date_column, kind, repositories):
    """Le um arquivo agrupado de pull requests ou issues, mantendo os artefatos dos periodos."""
    df = pd.read_excel(path, usecols=['number', 'author_login', 'Origin', date_column])
    df['date'] = pd.to_datetime(df[date_column], errors='coerce', utc=True).dt.tz_localize(None)
    df = df[in_periods(df['date'])].copy()
    path_part = 'pull' if kind == 'PR' else 'issues'
    df['link'] = [
        f"https://github.com/{repositories[origin][0]}/{repositories[origin][1]}/{path_part}/{int(number)}"
        if origin in repositories else '' for origin, number in zip(df['Origin'], df['number'])
    ]
    df['author'] = df['author_login'].fillna('(sem autor)').astype(str)
    df['metodo'] = df['author_login'].map(is_bot_login)
    return df[['Origin', 'author', 'link', 'metodo']]


def load_commits(repositories):
    """Le os commits de todos os repositorios, mantendo os dos periodos."""
    frames = []
    files = sorted(glob.glob(os.path.join(REPOS_DIR, '*', '*_commits.xlsx')))
    for index, path in enumerate(files, start=1):
        print(f'  lendo commits {index}/{len(files)}: {os.path.basename(path)}')
        origin = os.path.basename(os.path.dirname(path))
        df = pd.read_excel(path, usecols=['hash', 'author_date', 'author_email'])
        df['date'] = pd.to_datetime(df['author_date'], errors='coerce', utc=True).dt.tz_localize(None)
        df = df[in_periods(df['date'])].copy()
        owner, name = repositories.get(origin, ('', ''))
        df['link'] = [f"https://github.com/{owner}/{name}/commit/{commit_hash}" for commit_hash in df['hash']]
        df['author'] = df['author_email'].fillna('(sem autor)').astype(str)
        df['metodo'] = df['author_email'].map(is_bot_email)
        df['Origin'] = origin
        frames.append(df[['Origin', 'author', 'link', 'metodo']])
    return pd.concat(frames, ignore_index=True)


def main():
    if os.path.exists(BOT_VALIDATION_LABELS_FILE):
        print(f"O arquivo '{BOT_VALIDATION_LABELS_FILE}' ja existe e pode conter rotulos manuais.")
        print('Apague-o manualmente se quiser sortear novas amostras.')
        return

    os.makedirs(BOTS_DIR, exist_ok=True)
    load_bot_accounts()
    repositories = load_repositories()

    print('Lendo commits...')
    populations = [('Commit', load_commits(repositories))]
    for kind, sources in (
        ('PR', ((PRS_CREATEDAT_GROUPED_BY_MONTH_FILE, 'createdAt'), (PRS_MERGEDAT_GROUPED_BY_MONTH_FILE, 'mergedAt'))),
        ('Issue', ((ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE, 'createdAt'), (ISSUES_BUG_GROUPED_BY_MONTH_FILE, 'createdAt'))),
    ):
        print(f'Lendo {kind}s...')
        frames = [load_grouped_file(path, date_column, kind, repositories) for path, date_column in sources]
        # Um mesmo artefato pode aparecer nos dois arquivos e entra uma unica vez na populacao
        populations.append((kind, pd.concat(frames, ignore_index=True).drop_duplicates(subset='link')))

    samples = []
    sizes = []
    for kind, population in populations:
        n = cochran_sample_size(len(population))
        sample = population.sample(n=n, random_state=RANDOM_STATE).copy()
        sample['Tipo'] = kind
        samples.append(sample)
        sizes.append({'Tipo': kind, 'Populacao (N)': len(population), 'Amostra (n)': n})

    df_sample = pd.concat(samples, ignore_index=True)
    df_sizes = pd.DataFrame(sizes)

    # Uma linha por autor dentro de cada tipo de artefato, sem a decisao do metodo
    df_labels = (
        df_sample.groupby(['Tipo', 'author'])['link']
        .apply(lambda links: '\n'.join(sorted(set(links))))
        .reset_index()
        .rename(columns={'author': 'Autor', 'link': 'Links'})
    )
    df_labels['Perfil'] = [
        f"https://github.com/{author}" if kind != 'Commit' and author != '(sem autor)' else ''
        for kind, author in zip(df_labels['Tipo'], df_labels['Autor'])
    ]
    df_labels['rotulo'] = ''
    df_labels =df_labels[['Tipo', 'Autor', 'Perfil', 'Links', 'rotulo']]

    with pd.ExcelWriter(BOT_VALIDATION_SAMPLE_FILE) as writer:
        df_sample[['Tipo', 'Origin', 'author', 'link', 'metodo']].to_excel(writer, sheet_name='amostra', index=False)
        df_sizes.to_excel(writer, sheet_name='tamanhos', index=False)
    df_labels.to_excel(BOT_VALIDATION_LABELS_FILE, index=False)

    print()
    print('=' * 72)
    print('TAMANHO DAS AMOSTRAS (Cochran, 90% de confianca e 10% de margem de erro)')
    print('=' * 72)
    print(df_sizes.to_string(index=False))
    print()
    print(f'Artefatos sorteados: {len(df_sample):,}   linhas para rotular: {len(df_labels):,}')
    print(f"Amostra salva em '{BOT_VALIDATION_SAMPLE_FILE}' (nao abrir antes de rotular).")
    print(f"Planilha de rotulacao salva em '{BOT_VALIDATION_LABELS_FILE}'.")


if __name__ == '__main__':
    main()
