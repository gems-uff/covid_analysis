import collect
import filter_repos

def main():	 
	print("INICIANDO BUSCA DE REPOSITÓRIOS...\n")
	collect.main()
	print("\nBUSCA FINALIZADA")
	print("-" * 100)
	
	print("INICIANDO FILTRAGEM DE REPOSITÓRIOS...\n")
	filter_repos.main()
	print("\nFILTRAGEM FINALIZADA")
	print("-" * 100)

	# print("\nINICIANDO CLONAGEM COM FILTRAGEM INICIAL DOS REPOSITÓRIOS...\n")
	# filter_repos_authors.main()
	# print("\nCLONAGEM FINALIZADA")
	# print("-" * 100)
	
	# print("\nINICIANDO GERAÇÃO DO CSV COM TODOS OS COMMITS...\n")
	# create_csv_all_commits.main()
	# print("\nGERAÇÃO FINALIZADA")
	# print("-" * 100)

	# print("\nINICIANDO COLETA DE TODAS AS ISSUES...\n")
	# create_csv_all_issues.main()
	# print("\nCOLETA DE ISSUES FINALIZADA")
	# print("-" * 100)

	# print("\nINICIANDO CÁLCULO DO NÚMERO TOTAL DE AUTORES POR REPOSITÓRIO...\n")
	# get_numero_total_autores.main()
	# print("\nCÁLCULO FINALIZADO")
	# print("-" * 100)

if __name__ == "__main__":
	main()