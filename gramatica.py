import itertools

class Gramatica:
    def __init__(self, regras, inicial='S'):
        self.regras = regras
        self.inicial = inicial
        self.log_buffer = []
        self.contador_var = 1 # Para criar variáveis novas (X1, X2...)

    def log(self, mensagem):
        print(mensagem)
        self.log_buffer.append(mensagem)

    def get_log_content(self):
        """Retorna o conteúdo do log como uma string única."""
        return "\n".join(self.log_buffer)

    def print_regras(self, titulo="Gramática Atual"):
        saida = [f"--- {titulo} ---"]
        vars_ordenadas = [self.inicial] + [v for v in self.regras if v != self.inicial]
        
        for var in vars_ordenadas:
            if var in self.regras:
                prods = sorted(list(self.regras[var]))
                if prods:
                    line = f"{var} -> {' | '.join(prods)}"
                    saida.append(line)
        
        saida.append("-" * 30 + "\n")
        texto = "\n".join(saida)
        self.log(texto)

    # --- MÉTODOS DE SIMPLIFICAÇÃO ---

    def remover_producoes_vazias(self):
        self.log(">> INICIANDO REMOÇÃO DE PRODUÇÕES VAZIAS (&)...")
        anulaveis = set()
        
        # Encontrar anuláveis
        while True:
            tamanho_anterior = len(anulaveis)
            for var, producoes in self.regras.items():
                for prod in producoes:
                    if prod == '&':
                        anulaveis.add(var)
                    elif all(c in anulaveis for c in prod):
                        anulaveis.add(var)
            if len(anulaveis) == tamanho_anterior:
                break
        
        self.log(f"Variáveis Anuláveis identificadas: {anulaveis}")

        # Criar novas produções
        novas_regras = {}
        for var in self.regras:
            novas_regras[var] = set()
            for prod in self.regras[var]:
                if prod == '&': continue
                
                indices_anulaveis = [i for i, char in enumerate(prod) if char in anulaveis]
                for n in range(len(indices_anulaveis) + 1):
                    for subset_indices in itertools.combinations(indices_anulaveis, n):
                        nova_prod_list = []
                        indices_para_remover = set(subset_indices)
                        for i, char in enumerate(prod):
                            if i not in indices_para_remover:
                                nova_prod_list.append(char)
                        
                        nova_prod = "".join(nova_prod_list)
                        if nova_prod:
                            novas_regras[var].add(nova_prod)
        self.regras = novas_regras
        self.print_regras("Após Remoção de &")

    def remover_producoes_unitarias(self):
        self.log(">> INICIANDO REMOÇÃO DE PRODUÇÕES UNITÁRIAS...")
        unitarios = {v: {v} for v in self.regras}
        
        changed = True
        while changed:
            changed = False
            for A in self.regras:
                for B in list(unitarios[A]):
                    if B in self.regras:
                        for prod in self.regras[B]:
                            if len(prod) == 1 and prod.isupper() and prod in self.regras:
                                if prod not in unitarios[A]:
                                    unitarios[A].add(prod)
                                    changed = True
        
        novas_regras = {}
        for A in self.regras:
            novas_regras[A] = set()
            for B in unitarios[A]:
                if B in self.regras:
                    for prod in self.regras[B]:
                        if not (len(prod) == 1 and prod.isupper()):
                            novas_regras[A].add(prod)
        self.regras = novas_regras
        self.print_regras("Após Remoção de Unitárias")

    def remover_simbolos_inuteis(self):
        self.log(">> INICIANDO REMOÇÃO DE SÍMBOLOS INÚTEIS...")
        
        # 1. Identificar Geradores (Quem consegue chegar a terminais?)
        # Inicializa apenas com quem tem produção direta para terminais
        geradores = set()
        while True:
            tamanho_anterior = len(geradores)
            for var, producoes in self.regras.items():
                for prod in producoes:
                    # Verifica se a produção é composta apenas por Terminais ou Vars Geradoras
                    eh_gerador = True
                    for char in prod:
                        # Se for Maiúscula (Variável) e não estiver nos geradores, falha
                        if char.isupper() and char not in geradores:
                            eh_gerador = False
                            break
                    if eh_gerador:
                        geradores.add(var)
                        break # Basta uma produção válida para a variável ser geradora
            if len(geradores) == tamanho_anterior:
                break
        
        self.log(f"   -> Variáveis Vivas (Geradoras): {geradores}")
        vars_mortas = set(self.regras.keys()) - geradores
        if vars_mortas:
            self.log(f"   -> Variáveis Mortas (Não geram terminais): {vars_mortas}")

        # Atualiza as regras mantendo apenas as produções válidas
        temp_regras = {}
        for var in geradores:
            temp_regras[var] = set()
            for prod in self.regras[var]:
                # Só mantém a produção se TODAS as variáveis nela forem geradoras
                if all((not c.isupper()) or (c in geradores) for c in prod):
                    temp_regras[var].add(prod)
        self.regras = temp_regras

        # 2. Identificar Alcançáveis (A partir de S)
        if self.inicial not in self.regras:
            self.log("   -> ERRO CRÍTICO: O Símbolo Inicial não é gerador. A gramática ficou vazia.")
            self.regras = {}
            return

        alcancaveis = {self.inicial}
        fila = [self.inicial]
        
        while fila:
            curr = fila.pop(0)
            if curr in self.regras:
                for prod in self.regras[curr]:
                    for char in prod:
                        if char.isupper() and char not in alcancaveis:
                            if char in self.regras: # Só adiciona se existir nas regras filtradas
                                alcancaveis.add(char)
                                fila.append(char)
        
        self.log(f"   -> Variáveis Alcançáveis a partir de S: {alcancaveis}")
        
        # Filtrar inalcançáveis
        final_regras = {}
        for var in alcancaveis:
            if var in self.regras:
                final_regras[var] = self.regras[var]
        
        self.regras = final_regras
        self.print_regras("Após Remoção de Inúteis")
    # --- FORMA NORMAL DE CHOMSKY ---

    def para_chomsky(self):
        self.log("\n=== CONVERTENDO PARA FORMA NORMAL DE CHOMSKY ===")
        self.remover_producoes_vazias()
        self.remover_producoes_unitarias()
        self.remover_simbolos_inuteis()

        def nova_var():
            v = f"X{self.contador_var}"
            self.contador_var += 1
            return v

        # Etapa 1: Terminais isolados
        term_map = {}
        temp = {}
        for v, prods in self.regras.items():
            temp[v] = set()
            for prod in prods:
                if len(prod) > 1:
                    novo = ""
                    for c in prod:
                        if not c.isupper():
                            if c not in term_map:
                                nv = nova_var()
                                term_map[c] = nv
                                if nv not in temp: temp[nv] = set()
                                temp[nv].add(c)
                            novo += term_map[c]
                        else: novo += c
                    temp[v].add(novo)
                else: temp[v].add(prod)
        
        for t, v in term_map.items(): 
            if v not in temp: temp[v] = set(); temp[v].add(t)
        self.regras = temp
        self.print_regras("Chomsky: Terminais Isolados")

        # Etapa 2: Binarização
        final = {}
        fila = list(self.regras.items())
        while fila:
            v, prods = fila.pop(0)
            if v not in final: final[v] = set()
            
            for prod in prods:
                # Tokenizer simples para lidar com X1, X10...
                tokens = []
                i = 0
                while i < len(prod):
                    if prod[i].isupper():
                        acc = prod[i]; i+=1
                        while i < len(prod) and prod[i].isdigit(): acc += prod[i]; i+=1
                        tokens.append(acc)
                    else: tokens.append(prod[i]); i+=1
                
                if len(tokens) > 2:
                    nv = nova_var()
                    resto = "".join(tokens[1:])
                    final[v].add(tokens[0] + nv)
                    fila.append((nv, {resto}))
                else:
                    final[v].add(prod)
        
        self.regras = final
        self.print_regras("Chomsky: Final")

# --- FORMA NORMAL DE GREIBACH ---

    def para_greibach(self):
        self.para_chomsky()
        self.log("\n=== CONVERTENDO PARA FORMA NORMAL DE GREIBACH ===")

        variaveis = list(self.regras.keys())
        
        # Garante que o Inicial seja o primeiro
        if self.inicial in variaveis:
            variaveis.remove(self.inicial)
            variaveis.insert(0, self.inicial)
        
        for i in range(len(variaveis)):
            var_i = variaveis[i]
            
            for j in range(i):
                var_j = variaveis[j]
                novas_prods = set()
                prods_atuais = list(self.regras[var_i])
                
                for prod in prods_atuais:
                    if prod.startswith(var_j):
                        suffix = prod[len(var_j):]
                        
                        for corpo_j in self.regras[var_j]:
                            novas_prods.add(corpo_j + suffix)
                    else:
                        novas_prods.add(prod)
                
                self.regras[var_i] = novas_prods

            # Eliminar recursão à esquerda imediata (Ai -> Ai alpha)
            # Separa em recursivas e não recursivas
            recursivas = []
            nao_recursivas = []
            
            for prod in self.regras[var_i]:
                if prod.startswith(var_i):
                    recursivas.append(prod[len(var_i):]) 
                else:
                    nao_recursivas.append(prod)
            
            if recursivas:
                nova_z = f"Z_{var_i}"
                self.regras[nova_z] = set()
                
                # Regras antigas de Ai agora apontam para Z
                # Ai -> beta | beta Z
                self.regras[var_i] = set()
                for beta in nao_recursivas:
                    self.regras[var_i].add(beta)
                    self.regras[var_i].add(beta + nova_z)
                
                # Regras de Z
                # Z -> alpha | alpha Z
                for alpha in recursivas:
                    self.regras[nova_z].add(alpha)
                    self.regras[nova_z].add(alpha + nova_z)
                
                # Adiciona Z à lista de variáveis
                variaveis.append(nova_z)

        self.print_regras("Greibach: Passo Intermediário (Ordenado)")

        # Substituição Reversa (Back-substitution)
        for i in range(len(variaveis) - 1, -1, -1):
            var_i = variaveis[i]
            
            novas_prods = set()
            for prod in self.regras[var_i]:
                primeiro_simbolo = self._get_primeiro_simbolo(prod) # Helper necessário
                
                if self._eh_variavel(primeiro_simbolo):
                    # Substitui
                    var_ref = primeiro_simbolo
                    suffix = prod[len(var_ref):]
                    
                    if var_ref in self.regras:
                        for corpo in self.regras[var_ref]:
                            novas_prods.add(corpo + suffix)
                else:
                    novas_prods.add(prod)
            
            self.regras[var_i] = novas_prods

        self.print_regras("Greibach: Final")

    # --- HELPERS PARA GREIBACH ---
    def _get_primeiro_simbolo(self, prod):
        """Retorna o primeiro token (seja terminal ou variável tipo X10)"""
        if not prod: return ""
        if not prod[0].isupper(): return prod[0] # Terminal simples
        
        # É variável, pode ser A ou X10 ou Z_S
        acc = prod[0]
        i = 1
        # Captura Z_... ou X... (letras, digitos, underscore)
        while i < len(prod) and (prod[i].isdigit() or prod[i] == '_'): 
            acc += prod[i]
            i += 1
        return acc

    def _eh_variavel(self, simbolo):
        """Verifica se o símbolo é uma variável conhecida"""
        return simbolo in self.regras