import os
import time
import pandas as pd
import requests
from pprint import pprint

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # raiz do repositorio, para importar src

from src.utils import (
    FILTERED_BY_SAMPLE_SIZE_FILE,
    GITHUB_TOKEN,
    GITHUB_GRAPHQL_URL,
    REPOS_DIR,
    BOTS_DIR,
    AUTHOR_TYPES_FILE,
    BOT_CANDIDATES_FILE
)
from src.bots.count_bots_per_period import PERIODS

# Consulta de um unico artefato, repetida com aliases para verificar varios autores por requisicao.
# O campo __typename do autor e 'Bot' quando o artefato foi aberto por um GitHub App.
PR_ALIAS = 'a{index}: repository(owner: "{owner}", name: "{name}") {{ pullRequest(number: {number}) {{ author {{ __typename login }} }} }}'
ISSUE_ALIAS = 'a{index}: repository(owner: "{owner}", name: "{name}") {{ issue(number: {number}) {{ author {{ __typename login }} }} }}'


def in_periods(dates):
    """Indica quais datas estao contidas em algum dos periodos analisados."""
    within = pd.Series(False, index=dates.index)
    for _, start, end in PERIODS:
        within |= (dates >= start) & (dates < end)
    return within


def collect_authors():
    """
    Reune, para cada identificador que abriu pull requests ou issues nos periodos analisados,
    um artefato de exemplo (repositorio, tipo e numero) para consultar o tipo do autor.
    """
    df_repos = pd.read_excel(FILTERED_BY_SAMPLE_SIZE_FILE)
    authors = {}

    for _, row in df_repos.iterrows():
        owner = row['owner']
        name = row['name']
        repo_dir_name = f"{owner}_{name}"
        complete_repo_dir = os.path.join(REPOS_DIR, repo_dir_name)
        print(f"Reading PRs and issues from {owner}/{name}...")

        for kind, date_columns in (('pr', ['createdAt', 'mergedAt']), ('issue', ['createdAt'])):
            suffix = 'prs' if kind == 'pr' else 'issues'
            excel_path = os.path.join(complete_repo_dir, f"{repo_dir_name}_{suffix}.xlsx")
            if not os.path.exists(excel_path):
                print(f"Arquivo {excel_path} não encontrado!")
                continue

            df = pd.read_excel(excel_path, usecols=['number', 'author_login'] + date_columns)
            within = pd.Series(False, index=df.index)
            for col in date_columns:
                within |= in_periods(pd.to_datetime(df[col], errors='coerce'))

            for _, artifact in df[within & df['author_login'].notna()].iterrows():
                login = str(artifact['author_login'])
                if login not in authors:
                    authors[login] = (kind, owner, name, int(artifact['number']))

    return authors


def build_query(batch):
    """Monta uma consulta com um alias por autor do lote."""
    lines = []
    for index, (login, (kind, owner, name, number)) in enumerate(batch):
        template = PR_ALIAS if kind == 'pr' else ISSUE_ALIAS
        lines.append(template.format(index=index, owner=owner, name=name, number=number))
    return 'query {\n' + '\n'.join(lines) + '\n}'


def fetch_author_types(authors, checked):
    """
    Consulta o tipo de cada autor ainda nao verificado usando a API v4 e controle AIMD,
    registrando cada resultado em AUTHOR_TYPES_FILE.
    """
    token = GITHUB_TOKEN
    if not token:
        print('Please, set the GITHUB_TOKEN environment variable.')
        exit(1)

    headers = {
        'Authorization': f'bearer {token}'
    }

    pending = [(login, artifact) for login, artifact in authors.items() if login not in checked]
    authorsPerPage = 1  # from 1 to 100

    # AIMD parameters for auto-tuning the page size
    ai = 1  # slow start: 1, 2, 4, 8 (max)
    md = 0.5

    while pending:
        print(f'Trying to retrieve the type of the next {authorsPerPage} authors...\nProgress: {len(checked)}/{len(authors)}')
        batch = pending[:authorsPerPage]

        request_payload = {
            'query': build_query(batch)
        }

        response = None
        try:
            response = requests.post(url=GITHUB_GRAPHQL_URL, json=request_payload, headers=headers)
            result = response.json()
        except Exception as e:
            if response:
                print(f'Failed with http code {response.status_code} reason {response.reason}.')
            else:
                print(f'Failed to send the request: {e}')

            authorsPerPage = int(max(1, authorsPerPage * md))  # using AIMD
            ai = 1  # resetting slow start
            time.sleep(2)
            continue

        if 'Retry-After' in response.headers:  # reached retry limit
            print(f'Waiting for {response.headers["Retry-After"]} seconds before continuing...', end=' ')
            time.sleep(int(response.headers['Retry-After']))

        if 'errors' in result:
            if 'timeout' in result['errors'][0]['message'].lower():  # reached timeout
                print(f'Timeout!', end=' ')
                authorsPerPage = int(max(1, authorsPerPage * md))  # using AIMD
                ai = 1  # resetting slow start
                continue
            elif not result.get('data'):  # some unexpected error
                pprint(result['errors'])
                exit(1)
            # Artefatos removidos do GitHub geram erros apenas no alias correspondente,
            # que fica nulo e e registrado como NOT_FOUND logo abaixo.

        if 'data' in result and result['data']:
            with open(AUTHOR_TYPES_FILE, "a") as file:
                for index, (login, (kind, _, _, _)) in enumerate(batch):
                    repository = result['data'].get(f'a{index}')
                    artifact = repository.get('pullRequest' if kind == 'pr' else 'issue') if repository else None
                    if artifact is None:
                        author_type = 'NOT_FOUND'
                    elif artifact.get('author') is None:
                        author_type = 'GHOST'
                    else:
                        author_type = artifact['author']['__typename']
                    checked[login] = author_type
                    file.write(f"{login}\t{author_type}\n")

            pending = pending[len(batch):]
            authorsPerPage = min(100, authorsPerPage + ai)  # using AIMD
            ai = min(8, ai * 2)  # slow start

        time.sleep(1)  # Wait 1 second before next request


def main():
    os.makedirs(BOTS_DIR, exist_ok=True)
    if not os.path.exists(AUTHOR_TYPES_FILE):
        open(AUTHOR_TYPES_FILE, 'w').close()

    with open(AUTHOR_TYPES_FILE, "r") as file:
        checked = dict(line.rstrip('\n').split('\t') for line in file if line.count('\t') == 1)

    authors = collect_authors()
    print(f"Authors found in the analyzed periods: {len(authors)} ({len(checked)} already checked)")

    fetch_author_types(authors, checked)

    bots = sorted(login for login, author_type in checked.items() if author_type == 'Bot')
    with open(BOT_CANDIDATES_FILE, "w") as file:
        for login in bots:
            file.write(f"{login}\n")

    print(f"\n{len(bots)} contas identificadas pelo GitHub como Bot:")
    for login in bots:
        print(f"  {login}")
    print(f"Salvo: {BOT_CANDIDATES_FILE}")
    print("Processamento concluído!")


if __name__ == "__main__":
    main()
