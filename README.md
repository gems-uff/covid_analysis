Esse é o TCC de Pedro Trinkenreich Henrique. O objetivo desse trabalho é identificar 5 questões:
- RQ1: O NÚMERO DE CONTRIBUIDORES FOI ALTERADO DURANTE O PERÍODO DA PANDEMIA?
- RQ2: A INTENÇÃO DE CONTRIBUIÇÃO FOI ALTERADA DURANTE O PERÍODO DA PANDEMIA?
- RQ3: A CONTRIBUIÇÃO EM SI FOI ALTERADA DURANTE O PERÍODO DA PANDEMIA?
- RQ4: A QUALIDADE DO PROJETO FOI ALTERADA DURANTE O PERÍODO DA PANDEMIA?
- RQ5: A DEMANDA DOS PROJETOS FOI ALTERADA DURANTE O PERÍODO DA PANDEMIA?

Para isso, criei esse projeto que faz 3 coisas:
1. Minera repositórios para coletar um corpus que satisfaz minhas questões de pesquisa
2. Analisa o resultado da mineração para entender o que ocorreu
3. Gera gráficos para visualizar o que ocorreu

Os scripts ficam em src, separados por categoria:
- src/collection - coleta e seleção do corpus
- src/processing - montagem das planilhas de análise
- src/plots - gráficos
- src/bots - participação de contas automatizadas e validação da classificação

Todos os scripts devem ser executados a partir da raiz do repositório como módulos, por exemplo: python -m src.collection.collect

A ordem de execução é a seguinte:
1. src/collection/collect.py - Coleta todos os repositórios que satisfazem alguns dos filtros de seleção de corpus
2. src/collection/filter_by_commits_prs_issues.py - Adiciona à filtragem número de commits, prs e issues
3. src/collection/filter_by_sample_size.py - Seleciona apenas 64 repositórios, baseado na conta de sample size
4. src/collection/filter_by_authors_and_get_xlsx_commits.py - Adiciona o filtro de número de contribuidores e gera um excel com todos os commits para cada repositório. Clona localmente cada repositório e remove o clone após gerar o excel
5. src/collection/get_xlsx_prs_github.py e src/collection/get_xlsx_issues_github.py - Gera um excel com as respectivas métricas de cada arquivo para cada repositório, pegando os dados da API V4 do GitHub
6. src/processing/create_xlsx_all_createdAt.py, src/processing/create_xlsx_all_mergedAt.py e src/processing/create_xlsx_issues_bug.py - Gera um excel com as respectivas métricas de cada arquivo com todos os itens de todos os repositórios que estão presentes no período analisado
7. src/processing/create_json_commits.py e src/processing/create_json_prs_issues.py - Criam um json com os dados crus para serem utilizados para a criação da planilha que será utilizada para a análise dos resultados
8. src/processing/create_xlsx_to_analysis.py - Cria as planilhas que serão lidas pelos notebook
9. notebooks - Executar os notebooks para saber as respostas para as questões:
    - RQ1: new_authors.ipynb
    - RQ2: prs_createdAt.ipynb
    - RQ3: prs_mergedAt.ipynb
    - RQ4: issues_createdAt.ipynb
    - RQ5: issues_bug.ipynb

Para a participação de contas automatizadas, a ordem de execução é:
1. src/bots/list_bot_candidates.py - Consulta na API V4 do GitHub o tipo de cada autor de pull requests e issues dos períodos analisados e lista as contas do tipo Bot
2. src/bots/count_bots_per_period.py - Calcula, por artefato e por período, o percentual criado por contas automatizadas
3. src/bots/sample_bot_validation.py - Sorteia as amostras para a validação manual e gera a planilha de rotulação
4. src/bots/evaluate_bot_validation.py - Compara a rotulação manual com a classificação e calcula acurácia, precisão e recall

TO DO: O que precisa ser feito para o projeto funcionar
