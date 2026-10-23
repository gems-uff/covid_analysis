import glob
import os

import pandas as pd

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # raiz do repositorio, para importar src

from src.utils import (
    BOTS_DIR,
    REPOS_DIR,
    PRS_CREATEDAT_GROUPED_BY_MONTH_FILE,
    PRS_MERGEDAT_GROUPED_BY_MONTH_FILE,
    ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE,
    ISSUES_BUG_GROUPED_BY_MONTH_FILE,
    BOTS_PER_PERIOD_FILE,
    BOT_CANDIDATES_FILE
)

PERIODS = [
    ('03/2018-02/2020', '2018-03-01', '2020-03-01'),
    ('03/2020-02/2022', '2020-03-01', '2022-03-01'),
    ('03/2023-02/2025', '2023-03-01', '2025-03-01'),
]

BOT_SUFFIXES = ('[bot]', '-bot', '_bot', '-robot', '_robot')

# Contas que o GitHub identifica como Bot, preenchidas por load_bot_accounts()
BOT_ACCOUNTS = set()


def load_bot_accounts():
    """Le as contas identificadas pelo GitHub como Bot, geradas por list_bot_candidates.py."""
    with open(BOT_CANDIDATES_FILE, 'r') as file:
        BOT_ACCOUNTS.update(line.strip().lower() for line in file if line.strip())


def is_bot_login(login):
    """Classifica um identificador de conta do GitHub como automatizado."""
    if not isinstance(login, str):
        return False
    name = login.strip().lower()
    return name in BOT_ACCOUNTS or name.endswith(BOT_SUFFIXES)


def is_bot_email(email):
    """Classifica o e-mail de autor de um commit como automatizado.

    Apenas os enderecos fornecidos pelo GitHub, nas formas
    <id>+<login>@users.noreply.github.com e <login>@users.noreply.github.com,
    contem o identificador da conta. Neles aplica-se o mesmo criterio usado nos
    identificadores. Nos demais enderecos, aplica-se somente o criterio de sufixo
    a parte local, pois ela nao corresponde necessariamente a uma conta do GitHub.
    """
    if not isinstance(email, str):
        return False
    local, _, domain = email.strip().lower().partition('@')
    if domain == 'users.noreply.github.com':
        if '+' in local:
            local = local.split('+', 1)[1]
        return is_bot_login(local)
    return local.endswith(BOT_SUFFIXES)


def count_period(dates, is_bot_flags, start, end):
    """Conta artefatos totais e de bot dentro de um recorte temporal."""
    within = (dates >= start) & (dates < end)
    return int(within.sum()), int((within & is_bot_flags).sum())


def tally_grouped_file(path, date_column):
    """Apura um arquivo agrupado, usando author_login como chave de autoria."""
    df = pd.read_excel(path, usecols=[date_column, 'author_login'])
    dates = pd.to_datetime(df[date_column], errors='coerce', utc=True).dt.tz_localize(None)
    flags = df['author_login'].map(is_bot_login)
    return [count_period(dates, flags, start, end) for _, start, end in PERIODS]


def tally_commits():
    """Apura os commits de todos os repositorios, usando author_email."""
    totals = [[0, 0] for _ in PERIODS]
    files = sorted(glob.glob(os.path.join(REPOS_DIR, '*', '*_commits.xlsx')))
    for index, path in enumerate(files, start=1):
        print(f'  lendo commits {index}/{len(files)}: {os.path.basename(path)}')
        try:
            df = pd.read_excel(path, usecols=['author_date', 'author_email'])
        except Exception as error:
            print(f'    ignorado ({error})')
            continue
        dates = pd.to_datetime(df['author_date'], errors='coerce', utc=True).dt.tz_localize(None)
        flags = df['author_email'].map(is_bot_email)
        for slot, (_, start, end) in enumerate(PERIODS):
            total, bots = count_period(dates, flags, start, end)
            totals[slot][0] += total
            totals[slot][1] += bots
    return [tuple(pair) for pair in totals]


def main():
    os.makedirs(BOTS_DIR, exist_ok=True)
    load_bot_accounts()
    print(f'Contas identificadas pelo GitHub como Bot: {len(BOT_ACCOUNTS)}')

    print('Apurando commits...')
    results = {'Commits': tally_commits()}

    for label, path, date_column in (
        ('Pull Requests abertos', PRS_CREATEDAT_GROUPED_BY_MONTH_FILE, 'createdAt'),
        ('Pull Requests mesclados', PRS_MERGEDAT_GROUPED_BY_MONTH_FILE, 'mergedAt'),
        ('Issues criadas', ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE, 'createdAt'),
        ('Issues de bug criadas', ISSUES_BUG_GROUPED_BY_MONTH_FILE, 'createdAt'),
    ):
        print(f'Apurando {label.lower()}...')
        results[label] = tally_grouped_file(path, date_column)

    rows = []
    for artifact, per_period in results.items():
        for (period, _, _), (total, bots) in zip(PERIODS, per_period):
            share = 100 * bots / total if total else 0.0
            rows.append({
                'Artefato': artifact,
                'Periodo': period,
                'Total': total,
                'De bot': bots,
                'Percentual de bot': round(share, 2),
            })
    table = pd.DataFrame(rows)

    print()
    print('=' * 72)
    print('PARTICIPACAO DE CONTAS AUTOMATIZADAS, POR ARTEFATO E POR PERIODO')
    print('=' * 72)
    for artifact, per_period in results.items():
        print()
        print(artifact)
        print(f"  {'Periodo':<18}{'Total':>12}{'De bot':>12}{'% de bot':>11}")
        print('  ' + '-' * 53)
        for (period, _, _), (total, bots) in zip(PERIODS, per_period):
            share = 100 * bots / total if total else 0.0
            print(f'  {period:<18}{total:>12,}{bots:>12,}{share:>10.1f}%')

    table.to_excel(BOTS_PER_PERIOD_FILE, index=False)
    print()
    print(f"Resultados salvos em '{BOTS_PER_PERIOD_FILE}'.")


if __name__ == '__main__':
    main()
