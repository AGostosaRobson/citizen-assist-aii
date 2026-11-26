import csv


class Assistente:
    def __init__(self, nome, base):
        self.nome = nome
        self.base = base

    def _confirmar(self, mensagem):
        while True:
            resposta = input(mensagem).strip().lower()
            if resposta in ("s", "n"):
                return resposta == "s"
            print("Entrada inválida. Digite 's' ou 'n'.")

    def perguntar(self):
        while True:
            pergunta = input("\nDigite sua dúvida (0 para voltar): ").strip()
            if pergunta == "0":
                return
            if not pergunta:
                print("Digite uma pergunta válida.")
                continue

            qtd_digitos = sum(1 for caractere in pergunta if caractere.isdigit())
            if qtd_digitos >= 8 or "@" in pergunta:
                print("Pergunta recusada: não informe dados pessoais (como CPF, telefone ou e-mail).")
                continue

            resultados = self.base.buscar(pergunta)

            if not resultados or resultados[0][0] < 3:
                print("Não encontrei uma orientação confiável para essa dúvida.")
                if self._confirmar("Quer procurar pelas categorias? (s/n): "):
                    escolhida = self.navegar()
                    if escolhida is not None:
                        if self._confirmar("Essa orientação respondeu sua dúvida? (s/n): "):
                            self.aprender(pergunta, escolhida)
            else:
                pontos, orientacao = resultados[0]
                confianca = "ALTA" if pontos >= 6 else "MÉDIA"
                print(f"\nConfiança: {confianca} ({pontos} pontos)")
                orientacao.exibir()
                orientacao.registrar_acesso()
                self.base.salvar()

                if not self._confirmar("Essa orientação respondeu sua dúvida? (s/n): "):
                    if self._confirmar("Quer procurar pelas categorias? (s/n): "):
                        escolhida = self.navegar()
                        if escolhida is not None:
                            if self._confirmar("Essa orientação respondeu sua dúvida? (s/n): "):
                                self.aprender(pergunta, escolhida)

    def navegar(self):
        categorias = sorted({orientacao.categoria for orientacao in self.base.orientacoes})

        while True:
            print()
            print(" ".join(f"[{i}] {categoria}" for i, categoria in enumerate(categorias, 1)))
            escolha_categoria = input("Escolha a categoria (0 para voltar): ").strip()

            if escolha_categoria == "0":
                return None

            if not escolha_categoria.isdigit() or not (1 <= int(escolha_categoria) <= len(categorias)):
                print("Opção inválida.")
                continue

            categoria_selecionada = categorias[int(escolha_categoria) - 1]
            lista_orientacoes = [
                orientacao for orientacao in self.base.orientacoes
                if orientacao.categoria == categoria_selecionada
            ]

            while True:
                print()
                for i, orientacao in enumerate(lista_orientacoes, 1):
                    print(f"[{i}] {orientacao.titulo}")
                escolha_orientacao = input("Escolha a orientação (0 para voltar): ").strip()

                if escolha_orientacao == "0":
                    break

                if not escolha_orientacao.isdigit() or not (1 <= int(escolha_orientacao) <= len(lista_orientacoes)):
                    print("Opção inválida.")
                    continue

                orientacao = lista_orientacoes[int(escolha_orientacao) - 1]
                orientacao.exibir()
                orientacao.registrar_acesso()
                self.base.salvar()
                return orientacao

    def aprender(self, pergunta, orientacao):
        candidatas = self.base.palavras_novas(pergunta, orientacao)
        if not candidatas:
            print("Nenhuma palavra nova disponível para aprender.")
            return

        aprendidas = 0
        for palavra in candidatas:
            if self._confirmar(f"Aprender '{palavra}' para '{orientacao.titulo}'? (s/n): "):
                if orientacao.adicionar_palavra_chave(palavra):
                    aprendidas += 1

        if aprendidas > 0:
            self.base.salvar()
        print(f"{aprendidas} palavra(s)-chave aprendida(s).")

    def relatorio(self):
        print(f"\n=== Relatório de Uso - {self.nome} ===")

        print("\nTop 3 orientações mais acessadas:")
        mais_acessadas = self.base.ranking()
        if not mais_acessadas:
            print("Nenhuma orientação foi acessada ainda.")
        else:
            for i, orientacao in enumerate(mais_acessadas, 1):
                print(f"{i}. {orientacao.titulo} ({orientacao.categoria}) - {orientacao.acessos} acesso(s)")

        print("\nOrientações nunca acessadas:")
        nunca_acessadas = [orientacao for orientacao in self.base.orientacoes if orientacao.acessos == 0]
        if not nunca_acessadas:
            print("Todas as orientações já foram acessadas.")
        else:
            for orientacao in nunca_acessadas:
                print(f"- {orientacao.titulo} ({orientacao.categoria})")

        print("\nTotal de acessos por categoria:")
        acessos_por_categoria = {}
        for orientacao in self.base.orientacoes:
            categoria = orientacao.categoria
            acessos_por_categoria[categoria] = acessos_por_categoria.get(categoria, 0) + orientacao.acessos
        for categoria, total in acessos_por_categoria.items():
            print(f"- {categoria}: {total} acesso(s)")

    def exportar_csv(self):
        caminho = "data/relatorio.csv"
        campos = ["id", "categoria", "titulo", "acessos", "total_palavras_chave"]
        with open(caminho, "w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.DictWriter(arquivo, fieldnames=campos)
            escritor.writeheader()
            for orientacao in self.base.orientacoes:
                escritor.writerow({
                    "id": orientacao.id,
                    "categoria": orientacao.categoria,
                    "titulo": orientacao.titulo,
                    "acessos": orientacao.acessos,
                    "total_palavras_chave": len(orientacao.palavras_chave)
                })
        print(f"\nRelatório exportado para {caminho}.")
