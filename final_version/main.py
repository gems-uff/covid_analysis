import clone
import create_csv_all_commits
import get_numero_total_autores

def main():	
	print("INICIANDO CLONAGEM DOS REPOSITÓRIOS...\n")
	clone.main()
	print("\nCLONAGEM FINALIZADA")
	print("-" * 100)
	
	print("\nINICIANDO GERAÇÃO DO CSV COM TODOS OS COMMITS...\n")
	create_csv_all_commits.main()
	print("\nGERAÇÃO FINALIZADA")
	print("-" * 100)

	print("\nINICIANDO CÁLCULO DO NÚMERO TOTAL DE AUTORES POR REPOSITÓRIO...\n")
	get_numero_total_autores.main()
	print("\nCÁLCULO FINALIZADO")
	print("-" * 100)

if __name__ == "__main__":
	main()