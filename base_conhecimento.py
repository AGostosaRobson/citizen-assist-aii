import json
from orientacao import Orientacao

ACENTOS = {
    "á": "a", "à": "a", "ã": "a", "â": "a",
    "é": "e", "ê": "e",
    "í": "i",
    "ó": "o", "õ": "o", "ô": "o",
    "ú": "u",
    "ç": "c"
}

PALAVRAS_IGNORADAS = (
    "como", "onde", "quero", "preciso", "para", "qual", "quais",
    "quando", "quem", "pode", "posso", "fazer", "tirar", "pegar",
    "tenho", "esta", "este", "isso", "esse", "essa", "pelo", "pela",
    "sobre", "mais", "muito", "aqui", "voce", "minha", "minhas", "meus"
)


def normalizar(texto):
    texto = texto.lower().strip()
    for letra, troca in ACENTOS.items():
        texto = texto.replace(letra, troca)
    texto = texto.replace("-", " ")
    for sinal in "?!.,;:()":
        texto = texto.replace(sinal, " ")
    return " " + " ".join(texto.split()) + " "


class BaseConhecimento:
    def __init__(self, caminho_base="data/base_conhecimento.json", caminho_sinonimos="data/sinonimos.json"):
        self.caminho_base = caminho_base
        self.caminho_sinonimos = caminho_sinonimos
        self.orientacoes = []
        self.sinonimos = {}

    def carregar(self):
        with open(self.caminho_base, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
        self.orientacoes = [Orientacao(**item) for item in dados]

        with open(self.caminho_sinonimos, "r", encoding="utf-8") as arquivo:
            self.sinonimos = json.load(arquivo)

    def salvar(self):
        dados = [orientacao.para_dict() for orientacao in self.orientacoes]
        with open(self.caminho_base, "w", encoding="utf-8") as arquivo:
            json.dump(dados, arquivo, ensure_ascii=False, indent=2)

    def pontuar(self, pergunta, orientacao):
        pergunta_norm = normalizar(pergunta)
        titulo_norm = normalizar(orientacao.titulo)
        palavras_pergunta = set(pergunta_norm.split())
        palavras_titulo = set(titulo_norm.split())
        pontos = 0

        for palavra_chave in orientacao.palavras_chave:
            if f" {palavra_chave} " in pergunta_norm:
                pontos += 3

        for palavra in palavras_pergunta:
            if palavra in self.sinonimos:
                for sinonimo in self.sinonimos[palavra]:
                    if sinonimo in orientacao.palavras_chave:
                        pontos += 2

        for palavra in palavras_pergunta:
            if len(palavra) >= 4 and palavra in palavras_titulo:
                pontos += 1

        return pontos

    def buscar(self, pergunta):
        resultados = []
        for orientacao in self.orientacoes:
            pontos = self.pontuar(pergunta, orientacao)
            if pontos > 0:
                resultados.append((pontos, orientacao))
        resultados.sort(key=lambda item: item[0], reverse=True)
        return resultados

    def palavras_novas(self, pergunta, orientacao):
        palavras = normalizar(pergunta).split()
        candidatas = []
        for palavra in palavras:
            if (
                len(palavra) >= 4
                and palavra not in orientacao.palavras_chave
                and palavra not in PALAVRAS_IGNORADAS
                and palavra not in candidatas
            ):
                candidatas.append(palavra)
        return candidatas[:3]

    def ranking(self):
        acessadas = [orientacao for orientacao in self.orientacoes if orientacao.acessos > 0]
        acessadas.sort(key=lambda orientacao: orientacao.acessos, reverse=True)
        return acessadas[:3]
