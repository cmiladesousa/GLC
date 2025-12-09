from gramatica import Gramatica

def carregar_arquivo(caminho):
    regras = {}
    inicial = None
    
    try:
        with open(caminho, 'r', encoding='utf-8') as f:
            linhas = f.readlines()
        
        for linha in linhas:
            linha = linha.strip()
            if not linha: continue
            
            # Detectar definição explícita do Símbolo Inicial
            if linha.lower().startswith("inicial"):
                partes = linha.split("=")
                if len(partes) > 1:
                    inicial = partes[1].strip().replace("{", "").replace("}", "")
                continue

            # Detectar Regras de Produção
            if "->" in linha:
                esquerda, direita = linha.split("->")
                esquerda = esquerda.strip()
                
                partes = [p.strip() for p in direita.split("|")]
                
                if inicial is None: 
                    inicial = esquerda
                
                if esquerda not in regras: 
                    regras[esquerda] = set()
                
                for p in partes:
                    p_limpo = p.replace(" ", "")
                    regras[esquerda].add(p_limpo)

        return Gramatica(regras, inicial)

    except FileNotFoundError:
        print(f"Erro: O arquivo '{caminho}' não foi encontrado.")
        return None
    except Exception as e:
        print(f"Erro ao ler arquivo: {e}")
        return None

def salvar_log(gramatica, nome_arquivo="log_normalizacao.txt"):
    if not gramatica: return
    try:
        with open(nome_arquivo, "w", encoding="utf-8") as f:
            f.write(gramatica.get_log_content())
        print(f"\n[Sucesso] Log detalhado salvo em '{nome_arquivo}'")
    except Exception as e:
        print(f"Erro ao salvar log: {e}")