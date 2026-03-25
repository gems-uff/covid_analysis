import collect
import filter_by_authors_and_get_xlsx_commits
import filter_by_commits_prs_issues
import filter_by_sample_size
import get_xlsx_prs_github
import get_xlsx_issues_github

from utils import SAMPLE_SIZE

def main():	 
	print("INICIANDO BUSCA DE REPOSITÓRIOS...\n")
	collect.main()
	print("\nBUSCA FINALIZADA")
	print("-" * 100)

	print("INICIANDO FILTRAGEM DE REPOSITÓRIOS POR COMMITS, PULL REQUESTS E ISSUES...\n")
	filter_by_commits_prs_issues.main()
	print("\nBUSCA FINALIZADA")
	print("-" * 100)

	print(f"INICIANDO FILTRAGEM ALEATÓRIA DE REPOSITÓRIOS PARA UM SAMPLE SIZE DE {SAMPLE_SIZE} ITENS...\n")
	filter_by_sample_size.main()
	print("\nBUSCA FINALIZADA")
	print("-" * 100)
	
	print("INICIANDO FILTRAGEM POR AUTOR E INICIANDO CRIAÇÃO DOS XLSX COM DADOS DE COMMIT...\n")
	filter_by_authors_and_get_xlsx_commits.main()
	print("\nFILTRAGEM FINALIZADA")
	print("-" * 100)

	print("\nINICIANDO COLETA DE TODOS OS PULL REQUESTS...\n")
	get_xlsx_prs_github.main()
	print("\nCOLETA DE PULL REQUESTS FINALIZADA")
	print("-" * 100)

	print("\nINICIANDO COLETA DE TODAS AS ISSUES...\n")
	get_xlsx_issues_github.main()
	print("\nCOLETA DE ISSUES FINALIZADA")
	print("-" * 100)


if __name__ == "__main__":
	main()