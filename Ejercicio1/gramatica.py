from pathlib import Path
from nltk import CFG, Nonterminal

class Gramatica:

    def __init__(self, texto: str):
        self.cfg = CFG.fromstring(texto)

    @classmethod
    def desde_archivo(cls, ruta):
        texto = Path(ruta).read_text(encoding="utf-8-sig")
        return cls(texto)

    def obtener_cuadrupla(self) -> dict:

        no_terminales = {str(self.cfg.start())}
        terminales = set()
        reglas = []

        for produccion in self.cfg.productions():

            no_terminales.add(str(produccion.lhs()))
            reglas.append(str(produccion))

            for simbolo in produccion.rhs():

                if isinstance(simbolo, Nonterminal):
                    no_terminales.add(str(simbolo))
                else:
                    terminales.add(simbolo)

        return {
            "noterminales": sorted(no_terminales),
            "terminales": sorted(terminales),
            "simbolo_inicial": str(self.cfg.start()),
            "reglas": reglas
        }
