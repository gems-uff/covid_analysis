"""
Quantifica a participacao de contas automatizadas (bots) em cada artefato
minerado, separadamente, por recorte temporal.

Le exatamente os mesmos arquivos consumidos pelos notebooks de analise, de
modo que os totais aqui reportados coincidem com os do estudo:

    commits             -> resources/repos/<repo>/<repo>_commits.xlsx  (author_email)
    pull requests abertos  -> prs_createdAt_grouped_by_month.xlsx      (author_login)
    pull requests mesclados-> prs_mergedAt_grouped_by_month.xlsx       (author_login)
    issues criadas         -> issues_createdAt_grouped_by_month.xlsx   (author_login)
    issues de bug criadas  -> issues_bug_grouped_by_month.xlsx         (author_login)

Cada artefato e reportado de forma independente; nenhum total e somado a
outro. A saida vai para o terminal e para resources/analysis/bots_per_period.xlsx

Uso:
    python count_bots_per_period.py
"""
import glob
import os

import pandas as pd

from utils import (
    ANALYSIS_DIR,
    REPOS_DIR,
    PRS_CREATEDAT_GROUPED_BY_MONTH_FILE,
    PRS_MERGEDAT_GROUPED_BY_MONTH_FILE,
    ISSUES_CREATEDAT_GROUPED_BY_MONTH_FILE,
    ISSUES_BUG_GROUPED_BY_MONTH_FILE,
)

BOTS_PER_PERIOD_FILE = ANALYSIS_DIR + os.sep + 'bots_per_period.xlsx'

# Recortes temporais do estudo. O intervalo e fechado a esquerda e aberto a
# direita, igual ao usado na montagem das planilhas por periodo.
PERIODS = [
    ('03/2018-02/2020', '2018-03-01', '2020-03-01'),
    ('03/2020-02/2022', '2020-03-01', '2022-03-01'),
    ('03/2023-02/2025', '2023-03-01', '2025-03-01'),
]

# ---------------------------------------------------------------------------
# Criterio 1: contas cujo identificador termina em um sufixo de automacao.
# ---------------------------------------------------------------------------
BOT_SUFFIXES = ('[bot]', '-bot', '_bot', '-robot', '_robot')

# ---------------------------------------------------------------------------
# Criterio 2: contas de automacao amplamente difundidas cujos identificadores
# nao seguem o padrao acima. Lista curada manualmente.
# ---------------------------------------------------------------------------
KNOWN_BOTS = {
    'allcontributors',
    'bors',
    'cilium-renovate',
    'codecov',
    'copybara-service',
    'coveralls',
    'dependabot',
    'dependabot-preview',
    'gatsbybot',
    'github-actions',
    'graalvmbot',
    'greenkeeper',
    'imgbot',
    'lumberbot-app',
    'matticbot',
    'mergify',
    'pyup-bot',
    'renovate',
    'snyk-bot',
    'sonarrbot',
    'stale',
}


def is_bot_login(login):
    """Classifica um identificador de conta do GitHub como automatizado."""
    if not isinstance(login, str):
        return False
    name = login.strip().lower()
    return name in KNOWN_BOTS or name.endswith(BOT_SUFFIXES)


def is_bot_email(email):
    """Classifica o e-mail de autor de um commit como automatizado.

    O e-mail do GitHub para contas automatizadas tem a forma
    <id>+<login>@users.noreply.github.com, portanto a parte local e
    decomposta antes de aplicar o mesmo criterio usado nos identificadores.
    """
    if not isinstance(email, str):
        return False
    local = email.strip().lower().split('@')[0]
    if '+' in local:
        local = local.split('+', 1)[1]
    return is_bot_login(local)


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
    os.makedirs(ANALYSIS_DIR, exist_ok=True)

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
