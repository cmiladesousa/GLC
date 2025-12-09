from utils import carregar_arquivo, salvar_log

def main():
    print("=== Simulador de Normalização de GLC ===")
    print("Certifique-se que o arquivo .txt está na mesma pasta.")
    
    nome_arquivo = input("Digite o nome do arquivo (ex: gramatica.txt): ").strip()
    gramatica = carregar_arquivo(nome_arquivo)
    
    if gramatica:
        print("\nGramática carregada com sucesso!")
        gramatica.print_regras("Gramática Inicial")
        
        print("\nEscolha a normalização:")
        print("1 - Forma Normal de Chomsky (FNC)")
        print("2 - Forma Normal de Greibach (FNG)")
        print("3 - Apenas simplificar (Limpar a gramática)")
        
        opcao = input("Opção: ")
        
        if opcao == '1':
            gramatica.para_chomsky()
            salvar_log(gramatica)
        elif opcao == '2':
            gramatica.para_greibach()
            salvar_log(gramatica)
        elif opcao == '3':
            gramatica.remover_producoes_vazias()
            gramatica.remover_producoes_unitarias()
            gramatica.remover_simbolos_inuteis()
            salvar_log(gramatica)
        else:
            print("Opção inválida.")

if __name__ == "__main__":
    main()