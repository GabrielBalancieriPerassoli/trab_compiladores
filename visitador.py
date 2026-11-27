from __future__ import annotations
from arvore_ast import No


# ---------- VISITADOR ----------

class Visitador:

    def visita(self, no: No | None) -> str | None:
        if no is None:
            return
        nome_metodo = f'visita_{type(no).__name__}'
        visitor = getattr(self, nome_metodo, self.visita_padrao)
        return visitor(no)

    def visita_padrao(self, no: No) -> None:
        raise NotImplementedError(f"Visita não implementada: {type(no).__name__}")