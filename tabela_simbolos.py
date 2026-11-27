from __future__ import annotations
from dataclasses import dataclass, field


# ---------- TABELA DE SÍMBOLOS ----------

@dataclass
class Simbolo:
    nome: str
    categoria: str
    tipo: str
    nivel: int
    endereco: int | None = None
    parametros: list[str] = field(default_factory=list)
    rotulo_entrada: str | None = None
    rotulo_saida: str | None = None


class TabelaSimbolos:

    def __init__(self) -> None:
        self.escopos = [{}]
        self.nivel = 0

    def instala(self, simbolo: Simbolo) -> None:
        self.escopos[-1][simbolo.nome] = simbolo

    def busca(self, nome: str) -> Simbolo | None:
        for escopo in reversed(self.escopos):
            if nome in escopo:
                return escopo[nome]
        return None

    def existe_no_escopo(self, nome: str) -> bool:
        return nome in self.escopos[-1]

    def entrar_escopo(self) -> None:
        self.escopos.append({})
        self.nivel += 1

    def sair_escopo(self) -> None:
        self.escopos.pop()
        self.nivel -= 1