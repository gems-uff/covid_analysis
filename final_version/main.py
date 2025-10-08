import create_csv_all_commits
import filter_repos_local
import get_numero_total_autores
import create_csv_all_repos
import create_csv_all_issues

def main():	
	print("INICIANDO BUSCA E FILTRAGEM DE REPOSITÓRIOS...\n")
	create_csv_all_repos.main()
	print("\nBUSCA E FILTRAGEM FINALIZADA")
	print("-" * 100)
	
	print("\nINICIANDO CLONAGEM COM FILTRAGEM  INICIAL DOS REPOSITÓRIOS...\n")
	filter_repos_local.main()
	print("\nCLONAGEM FINALIZADA")
	print("-" * 100)
	
	print("\nINICIANDO GERAÇÃO DO CSV COM TODOS OS COMMITS...\n")
	create_csv_all_commits.main()
	print("\nGERAÇÃO FINALIZADA")
	print("-" * 100)

	print("\nINICIANDO COLETA DE TODAS AS ISSUES...\n")
	create_csv_all_issues.main()
	print("\nCOLETA DE ISSUES FINALIZADA")
	print("-" * 100)

	print("\nINICIANDO CÁLCULO DO NÚMERO TOTAL DE AUTORES POR REPOSITÓRIO...\n")
	get_numero_total_autores.main()
	print("\nCÁLCULO FINALIZADO")
	print("-" * 100)

if __name__ == "__main__":
	main()