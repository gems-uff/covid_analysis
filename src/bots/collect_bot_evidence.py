"""
Reune, para cada linha de BOT_VALIDATION_LABELS_FILE, as evidencias que a
rotulacao manual consulta no GitHub, para que o rotulador as leia numa so
planilha em vez de abrir cada link.

O script apenas coleta. A decisao entre 'bot' e 'humano' continua sendo manual
e e registrada na coluna 'rotulo' de BOT_VALIDATION_LABELS_FILE, que este script
nao altera. BOT_VALIDATION_SAMPLE_FILE (a decisao do metodo) nao e lido.

Para cada linha, coleta:
    - tipo da conta no GitHub (Bot = aplicativo), nome e bio do perfil;
    - titulo e corpo dos artefatos sorteados (os links da linha);
    - titulo e corpo de outros artefatos do mesmo autor no mesmo repositorio;
    - duas pistas para o rotulador conferir: texto que se declara gerado e
      mensagens com o mesmo modelo depois de cobrir nomes, versoes e numeros.

As respostas da API ficam em cache (EVIDENCE_CACHE_FILE). Se o script parar,
basta roda-lo de novo que ele continua de onde parou.
"""
import json
import os
import re
import sys
import time
from urllib.parse import quote

import pandas as pd
import requests
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # raiz do repositorio, para importar src

from src.utils import (
    BOTS_DIR,
    GITHUB_TOKEN,
    BOT_VALIDATION_LABELS_FILE
)

EVIDENCE_FILE = os.path.join(BOTS_DIR, 'bot_validation_evidence.xlsx')
EVIDENCE_CACHE_FILE = os.path.join(BOTS_DIR, 'bot_validation_evidence_cache.json')

API = 'https://api.github.com'
OTHERS_PER_AUTHOR = 6      # outros artefatos do mesmo autor a consultar
MAX_CHARS = 1500           # limite de cada mensagem na planilha
MIN_TEMPLATE_WORDS = 8     # mensagens curtas iguais ("fix typo") sao comuns entre pessoas
ONLY_UNLABELED = True      # True: so linhas com 'rotulo' vazio

LINK_RE = re.compile(r'https://github\.com/([^/]+)/([^/]+)/(commit|pull|issues)/([0-9a-fA-F]+)')

# Mensagens que o GitHub escreve quando uma pessoa clica num botao
GITHUB_BUTTON_RE = re.compile(
    r'^\s*(merge pull request #|merge branch |merge remote-tracking branch |update |create |delete |'
    r'rename |revert "|apply suggestions from code review|initial commit)',
    re.IGNORECASE
)
TRAILER_RE = re.compile(r'^\s*(signed-off-by|co-authored-by):', re.IGNORECASE)
DECLARATION_RE = re.compile(
    r'(automatically (generated|created|opened|updated|merged)|auto-?generated|'
    r'this (pr|pull request|issue|commit|change|update) (was|is|has been) (automatically )?(generated|created|opened) by|'
    r'automated (pr|pull request|message|commit|update|release)|i am a bot|i\'m a bot)',
    re.IGNORECASE
)

session = requests.Session()
cache = {}


def load_cache():
    if os.path.exists(EVIDENCE_CACHE_FILE):
        with open(EVIDENCE_CACHE_FILE, 'r', encoding='utf-8') as file:
            cache.update(json.load(file))


def save_cache():
    with open(EVIDENCE_CACHE_FILE, 'w', encoding='utf-8') as file:
        json.dump(cache, file)


def get(path, is_search=False):
    """GET na API REST, com cache, espera de limite e novas tentativas."""
    if path in cache:
        return cache[path]
    for attempt in range(5):
        try:
            response = session.get(API + path, timeout=30)
        except requests.RequestException as error:
            print(f'    falha de rede ({error}), tentando de novo...')
            time.sleep(5 * (attempt + 1))
            continue

        if response.status_code in (403, 429):
            reset = response.headers.get('X-RateLimit-Reset')
            retry_after = response.headers.get('Retry-After')
            if retry_after:
                wait = int(retry_after)
            elif response.headers.get('X-RateLimit-Remaining') == '0' and reset:
                wait = max(1, int(reset) - int(time.time()) + 2)
            else:
                wait = 60
            print(f'    limite da API, esperando {wait}s...')
            time.sleep(wait)
            continue

        if response.status_code in (404, 410, 422, 451):
            result = {'_erro': response.status_code}
        elif response.ok:
            result = response.json()
        else:
            print(f'    resposta {response.status_code}, tentando de novo...')
            time.sleep(5 * (attempt + 1))
            continue

        cache[path] = result
        if is_search:
            time.sleep(2.2)  # a busca permite 30 consultas por minuto
        return result
    return {'_erro': 'sem resposta'}


def clip(text):
    text = (text or '').strip()
    return text if len(text) <= MAX_CHARS else text[:MAX_CHARS] + ' [...]'


def skeleton(text):
    """Cobre nomes, versoes e numeros e retira as linhas que o GitHub acrescenta."""
    lines = [line for line in (text or '').splitlines() if not TRAILER_RE.match(line)]
    text = '\n'.join(lines)
    text = re.sub(r'https?://\S+', '_', text)
    text = re.sub(r'\[[^\]]*\]', '[_]', text)
    text = re.sub(r'`[^`]*`', '_', text)
    text = re.sub(r'@\S+', '_', text)
    text = re.sub(r'\S*\d\S*', '_', text)
    return re.sub(r'\s+', ' ', text).strip().lower()


def declaration_hint(texts):
    for text in texts:
        match = DECLARATION_RE.search(text or '')
        if match:
            start = max(0, match.start() - 40)
            return '...' + text[start:match.end() + 40].replace('\n', ' ') + '...'
    return ''


def template_hint(texts):
    """Indica mensagens com o mesmo modelo, sem contar as mensagens de botao do GitHub."""
    groups = {}
    for text in texts:
        if not text or GITHUB_BUTTON_RE.match(text):
            continue
        body = text.split('\n', 1)[1] if '\n' in text.strip() else ''
        keys = {skeleton(text), 'corpo: ' + skeleton(body) if skeleton(body) else ''}
        for key in keys:
            if len(key.split()) >= MIN_TEMPLATE_WORDS:
                groups[key] = groups.get(key, 0) + 1
    repeated = [(count, key) for key, count in groups.items() if count >= 2]
    if not repeated:
        return ''
    count, key = max(repeated)
    return f'{count} mensagens com o modelo: {key[:300]}'


def artifact_text(kind, data):
    if kind == 'commit':
        return (data.get('commit') or {}).get('message') or ''
    title = data.get('title') or ''
    body = data.get('body') or ''
    return f'{title}\n\n{body}'.strip()


def account_info(login):
    if not login:
        return {'tipo_conta': 'sem conta ligada', 'nome': '', 'bio': ''}
    if login == 'ghost':
        return {'tipo_conta': 'conta apagada', 'nome': '', 'bio': ''}
    user = get(f'/users/{quote(login)}')
    if '_erro' in user:
        return {'tipo_conta': f'perfil inacessivel ({user["_erro"]})', 'nome': '', 'bio': ''}
    kind = 'Bot (aplicativo)' if user.get('type') == 'Bot' else user.get('type', '')
    return {'tipo_conta': kind, 'nome': user.get('name') or '', 'bio': user.get('bio') or ''}


def other_messages(kind, owner, repo, login, email, exclude):
    """Titulo e corpo de outros artefatos do mesmo autor no mesmo repositorio."""
    texts = []
    if kind == 'commit':
        author = login or email
        if not author:
            return texts
        commits = get(f'/repos/{owner}/{repo}/commits?author={quote(author)}&per_page={OTHERS_PER_AUTHOR + 1}')
        if isinstance(commits, list):
            for commit in commits:
                if commit.get('sha', '').lower() not in exclude:
                    texts.append(artifact_text('commit', commit))
    else:
        if not login or login == 'ghost':
            return texts
        author = f'app/{login[:-5]}' if login.endswith('[bot]') else login
        qualifier = 'is:pr' if kind == 'pull' else 'is:issue'
        query = quote(f'repo:{owner}/{repo} author:{author} {qualifier}')
        result = get(f'/search/issues?q={query}&per_page={OTHERS_PER_AUTHOR + 1}', is_search=True)
        for item in result.get('items', []) if isinstance(result, dict) else []:
            if str(item.get('number')) not in exclude:
                texts.append(artifact_text(kind, item))
    return texts[:OTHERS_PER_AUTHOR]


def collect_row(kind_label, author_column, links_column):
    links = [match.groups() for match in LINK_RE.finditer(links_column or '')]
    if not links:
        return {'erros': 'nenhum link reconhecido'}

    sampled, errors, login = [], [], None
    for owner, repo, kind, ident in links:
        path = (f'/repos/{owner}/{repo}/commits/{ident}' if kind == 'commit'
                else f'/repos/{owner}/{repo}/{"pulls" if kind == "pull" else "issues"}/{ident}')
        data = get(path)
        if '_erro' in data:
            errors.append(f'{owner}/{repo} {ident[:10]}: {data["_erro"]}')
            continue
        sampled.append(artifact_text(kind, data))
        person = data.get('author') if kind == 'commit' else data.get('user')
        if person and not login:
            login = person.get('login')

    email = author_column if kind_label == 'Commit' and '@' in str(author_column) else None
    if kind_label == 'Commit' and not login and email and email.endswith('@users.noreply.github.com'):
        local = email.split('@')[0]
        login = local.split('+', 1)[1] if '+' in local else local

    info = account_info(login) if author_column != '(sem autor)' else {'tipo_conta': 'conta apagada', 'nome': '', 'bio': ''}

    first_owner, first_repo, first_kind, _ = links[0]
    exclude = {ident.lower() for _, _, _, ident in links}
    others = [] if author_column == '(sem autor)' else other_messages(first_kind, first_owner, first_repo, login, email, exclude)

    return {
        'login': login or '',
        **info,
        'mensagens_sorteadas': '\n\n---\n\n'.join(clip(text) for text in sampled),
        'outras_mensagens_do_autor': '\n\n---\n\n'.join(clip(text) for text in others),
        'pista_declaracao': declaration_hint(sampled + others),
        'pista_modelo_repetido': '' if author_column == '(sem autor)' else template_hint(sampled + others),
        'erros': '; '.join(errors),
    }


def main():
    if not GITHUB_TOKEN:
        print('Defina a variavel de ambiente GITHUB_TOKEN.')
        sys.exit(1)
    session.headers.update({
        'Authorization': f'Bearer {GITHUB_TOKEN}',
        'Accept': 'application/vnd.github+json',
        'X-GitHub-Api-Version': '2022-11-28',
    })
    load_cache()

    df = pd.read_excel(BOT_VALIDATION_LABELS_FILE)
    df['rotulo'] = df['rotulo'].fillna('').astype(str).str.strip()
    rows = df[df['rotulo'] == ''] if ONLY_UNLABELED else df
    print(f'Linhas a coletar: {len(rows)} de {len(df)}')

    records = []
    for position, (_, row) in enumerate(rows.iterrows(), start=1):
        print(f'[{position}/{len(rows)}] {row["Tipo"]} {row["Autor"]}')
        evidence = collect_row(row['Tipo'], str(row['Autor']), str(row['Links']))
        records.append({'Tipo': row['Tipo'], 'Autor': row['Autor'], 'Links': row['Links'], **evidence})
        if position % 20 == 0:
            save_cache()
    save_cache()

    columns = ['Tipo', 'Autor', 'login', 'tipo_conta', 'nome', 'bio', 'pista_declaracao',
               'pista_modelo_repetido', 'mensagens_sorteadas', 'outras_mensagens_do_autor', 'Links', 'erros']
    out = pd.DataFrame(records).reindex(columns=columns)
    out = out.apply(lambda column: column.map(lambda value: ILLEGAL_CHARACTERS_RE.sub('', value) if isinstance(value, str) else  value))
    with pd.ExcelWriter(EVIDENCE_FILE, engine='openpyxl') as writer:
        out.to_excel(writer, index=False, sheet_name='evidencias')
        sheet = writer.sheets['evidencias']
        widths = {'A': 9, 'B': 34, 'C': 22, 'D': 18, 'E': 22, 'F': 40, 'G': 40,
                  'H': 45, 'I': 70, 'J': 70, 'K': 45, 'L': 25}
        for letter, width in widths.items():
            sheet.column_dimensions[letter].width = width
        from openpyxl.styles import Alignment
        for row_cells in sheet.iter_rows(min_row=2):
            for cell in row_cells:
                cell.alignment = Alignment(wrap_text=True, vertical='top')
        sheet.freeze_panes = 'C2'

    print()
    print(f"Evidencias salvas em '{EVIDENCE_FILE}'.")
    print("Rotule na planilha de sempre, a coluna 'rotulo' de bot_validation_labels.xlsx.")


if __name__ == '__main__':
    main()
