# covid_analysis

Scripts, dados e notebooks do TCC "Analisando as atividades colaborativas em projetos de software de código aberto diante da pandemia e da popularização dos LLMs" (Pedro Trinkenreich Henrique, Ciência da Computação, UFF).

O estudo minera 64 repositórios populares do GitHub em três períodos de 24 meses:
- Pré: 03/2018 a 02/2020
- Durante: 03/2020 a 02/2022
- Pós: 03/2023 a 02/2025

Questões de pesquisa:
- RQ1: A quantidade de novos contribuidores mudou diante da pandemia e/ou da popularização dos LLMs?
- RQ2: A intenção de contribuição e/ou as contribuições integradas (merged) mudaram diante da pandemia e/ou da popularização dos LLMs?
- RQ3: A demanda e/ou a quantidade de bugs dos projetos mudaram diante da pandemia e/ou da popularização dos LLMs?

## Requisitos

- Python 3.12 ou mais recente
- Pacotes: `pip install pandas openpyxl numpy requests GitPython matplotlib seaborn scipy pingouin jupyter`
- Variável de ambiente `GITHUB_TOKEN`, necessária só para a coleta e para `src/bots/list_bot_candidates.py`

Todos os scripts são executados a partir da raiz do repositório como módulos, por exemplo `python -m src.plots.plot`.

## Reproduzir os resultados do artigo

Os arquivos publicados em `resources/` bastam para refazer os testes estatísticos e os gráficos, sem coletar nada de novo.

| RQ | Métrica | Notebook |
|---|---|---|
| RQ1 | Novos contribuidores | `new_authors.ipynb` |
| RQ2 | PRs criados | `prs_createdAt.ipynb` |
| RQ2 | PRs integrados | `prs_mergedAt.ipynb` |
| RQ2 | Razão de PRs integrados sobre PRs criados | `prs_mergedAt_per_createdAt.ipynb` |
| RQ3 | Issues totais | `issues_createdAt.ipynb` |
| RQ3 | Issues de bug | `issues_bug.ipynb` |
| RQ3 | Proporção de issues de bug | `issues_bug_per_createdAt.ipynb` |

Gráficos, salvos em `resources/plots`:
- `python -m src.plots.plot` gera os boxplots por período
- `python -m src.plots.plot_monthly` gera os boxplots mensais

Validação das contas automatizadas:
- `python -m src.bots.evaluate_bot_validation` recalcula a validação a partir da amostra e dos rótulos publicados

## Dados publicados

| Pasta | Conteúdo |
|---|---|
| `resources/collection` | Corpus em cada etapa: `all_projects.xlsx` (2.303), `filtered_by_commits_prs_issues.xlsx` (974) e `filtered_by_sample_size.xlsx` (lista dos 64 analisados) |
| `resources/processing` | Planilhas por período lidas pelos notebooks e pelos gráficos |
| `resources/repos` | Contagens mensais de cada repositório em JSON |
| `resources/bots` | Contas do tipo Bot, participação por período, amostra, rótulos e resultado da validação |

Os dados brutos de commits, PRs e issues não foram publicados porque contêm nomes, e-mails e logins dos autores.

## Executar a cadeia completa

A coleta depende da API do GitHub, que muda com o tempo. Executá-la de novo não retorna os mesmos repositórios nem as mesmas contagens. Além disso, o passo 3 sorteia uma nova amostra e sobrescreve a lista dos 64.

Coleta (`main.py` executa os passos 1 a 5 em sequência):
1. `src.collection.collect` busca os repositórios com pelo menos 5.000 estrelas, criados até 01/03/2016, com push nos últimos 90 dias, sem forks e não arquivados
2. `src.collection.filter_by_commits_prs_issues` mantém os que têm pelo menos 1.000 commits, 1.000 PRs e 1.000 issues
3. `src.collection.filter_by_sample_size` sorteia a amostra de 64
4. `src.collection.filter_by_authors_and_get_xlsx_commits` clona cada repositório, confere se tem pelo menos 10 contribuidores e gera a planilha de commits
5. `src.collection.get_xlsx_prs_github` e `src.collection.get_xlsx_issues_github` geram as planilhas de PRs e de issues pela API GraphQL

Auxiliares da coleta:
- `src.collection.trade_repo_per_new_one` troca um repositório da amostra por outro sorteado
- `src.collection.verify_all_files_were_created` confere se todos os arquivos foram gerados

Processamento, nesta ordem:
1. `src.processing.create_xlsx_all_createdAt`
2. `src.processing.create_xlsx_all_mergedAt`
3. `src.processing.create_xlsx_issues_bug`, que lê a saída do passo 1
4. `src.processing.create_json_commits` e `src.processing.create_json_prs_issues`
5. `src.processing.create_xlsx_to_analysis`

Contas automatizadas, depois do processamento:
1. `src.bots.list_bot_candidates`
2. `src.bots.count_bots_per_period`
3. `src.bots.sample_bot_validation`
4. Rotular manualmente `bot_validation_labels.xlsx`
5. `src.bots.evaluate_bot_validation`
