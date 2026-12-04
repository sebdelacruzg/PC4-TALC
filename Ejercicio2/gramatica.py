from pathlib import Path
from nltk import CFG, Nonterminal


class Gramatica:

    def __init__(
        self,
        noterminales,
        terminales,
        simbolo_inicial,
        reglas
    ):

        self.noterminales = frozenset(noterminales)
        self.terminales = frozenset(terminales)
        self.simbolo_inicial = simbolo_inicial
        self.reglas = tuple(reglas)

    @classmethod
    def desde_archivo(cls, ruta):

        texto = Path(ruta).read_text(
            encoding="utf-8-sig"
        )

        return cls.desde_texto(texto)

    @classmethod
    def desde_texto(cls, texto):

        cfg = CFG.fromstring(texto)

        reglas = cfg.productions()

        noterminales = {cfg.start()}
        terminales = set()

        for regla in reglas:

            noterminales.add(regla.lhs())

            for simbolo in regla.rhs():

                if isinstance(simbolo, Nonterminal):
                    noterminales.add(simbolo)
                else:
                    terminales.add(simbolo)

        return cls(
            noterminales,
            terminales,
            cfg.start(),
            reglas
        )

    def obtener_cuadrupla(self) -> dict:

        return {
            "noterminales": sorted(
                str(s) for s in self.noterminales
            ),
            "terminales": sorted(self.terminales),
            "simbolo_inicial": str(self.simbolo_inicial),
            "reglas": [
                str(regla) if regla.rhs()
                else f"{regla.lhs()} -> ε"
                for regla in self.reglas
            ]
        }
