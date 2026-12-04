from nltk import Nonterminal
from gramatica import Gramatica


class SimplificadorGramatica:

    def __init__(self, gramatica: Gramatica):

        self.gramatica = gramatica

    def eliminar_no_generativos(self):

        g = self.gramatica

        generativos = set()

        while True:

            nuevos = {
                regla.lhs()
                for regla in g.reglas
                if all(
                    simbolo in g.terminales
                    or simbolo in generativos
                    for simbolo in regla.rhs()
                )
            }

            if nuevos <= generativos:
                break

            generativos.update(nuevos)

        if g.simbolo_inicial not in generativos:

            return Gramatica(
                {g.simbolo_inicial},
                g.terminales,
                g.simbolo_inicial,
                []
            )

        reglas = [
            regla
            for regla in g.reglas
            if regla.lhs() in generativos
            and all(
                simbolo in g.terminales
                or simbolo in generativos
                for simbolo in regla.rhs()
            )
        ]

        return Gramatica(
            generativos,
            g.terminales,
            g.simbolo_inicial,
            reglas
        )

    @staticmethod
    def eliminar_no_alcanzables(gramatica):

        g = gramatica

        alcanzables = {g.simbolo_inicial}
        terminales = set()

        while True:

            anteriores = alcanzables.copy()

            for regla in g.reglas:

                if regla.lhs() in alcanzables:

                    for simbolo in regla.rhs():

                        if isinstance(simbolo, Nonterminal):
                            alcanzables.add(simbolo)
                        else:
                            terminales.add(simbolo)

            if alcanzables == anteriores:
                break

        reglas = [
            regla
            for regla in g.reglas
            if regla.lhs() in alcanzables
        ]

        return Gramatica(
            alcanzables,
            terminales,
            g.simbolo_inicial,
            reglas
        )

    def simplificar(self):

        intermedia = self.eliminar_no_generativos()

        final = self.eliminar_no_alcanzables(
            intermedia
        )

        return intermedia, final
