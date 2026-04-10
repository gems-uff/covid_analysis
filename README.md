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

A ordem de execução é a seguinte:
1. collect.py - Coleta todos os repositórios que satisfazem alguns dos filtros de seleção de corpus
2. filter_by_commits_prs_issues.py - Adiciona à filtragem número de commits, prs e issues
3. filter_by_sample_size.py - Seleciona apenas 64 repositórios, baseado na conta de sample size
4. filter_by_authors_and_get_xlsx_commits.py - Adiciona o filtro de número de contribuidores e gera um excel com todos os commits para cada repositório. Clona localmente cada repositório e remove o clone após gerar o excel
5. get_xlsx_prs_github.py e get_xlsx_issues_github.py - Gera um excel com as respectivas métricas de cada arquivo para cada repositório, pegando os dados da API V4 do GitHub
6. create_xlsx_all_createdAt.py, create_xlsx_all_mergedAt.py e create_xlsx_issues_bug.py - Gera um excel com as respectivas métricas de cada arquivo com todos os itens de todos os repositórios que estão presentes no período analisado
7. create_json_commits.py e create_json_prs_issues.py - Criam um json com os dados crus para serem utilizados para a criação da planilha que será utilizada para a análise dos resultados
8. create_xlsx_to_analysis.py - Cria as planilhas que serão lidas pelos notebook
9. notebooks - Executar os notebooks para saber as respostas para as questões:
    - RQ1: new_authors.ipynb
    - RQ2: prs_createdAt.ipynb
    - RQ3: prs_mergedAt.ipynb
    - RQ4: issues_createdAt.ipynb
    - RQ5: issues_bug.ipynb

TO DO: O que precisa ser feito para o projeto funcionar
