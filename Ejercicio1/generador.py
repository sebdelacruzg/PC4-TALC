import random
from math import inf
from nltk import Nonterminal, Tree
from gramatica import Gramatica


class GeneradorCadenas:

    def __init__(self, gramatica: Gramatica):
        self.gramatica = gramatica
        self.alturas = self._calcular_alturas()

    def _altura_produccion(self, produccion, alturas):

        alturas_hijos = [
            alturas.get(simbolo, inf)
            for simbolo in produccion.rhs()
            if isinstance(simbolo, Nonterminal)
        ]

        return 1 + max(alturas_hijos, default=0)

    def _calcular_alturas(self):

        alturas = {}
        cambio = True

        while cambio:

            cambio = False

            for produccion in self.gramatica.cfg.productions():

                variable = produccion.lhs()

                altura = self._altura_produccion(
                    produccion, alturas
                )

                if altura < alturas.get(variable, inf):

                    alturas[variable] = altura
                    cambio = True

        return alturas

    def generar(self, profundidad_maxima=12):

        inicial = self.gramatica.cfg.start()

        if inicial not in self.alturas:
            raise ValueError(
            )

        if profundidad_maxima < self.alturas[inicial]:
            raise ValueError(
            )

        arbol = self._expandir(inicial, profundidad_maxima)

        cadena = "".join(arbol.leaves())

        return cadena, arbol

    def _expandir(self, simbolo, profundidad):

        if not isinstance(simbolo, Nonterminal):
            return simbolo

        producciones = self.gramatica.cfg.productions(
            lhs=simbolo
        )

        opciones = [
            p for p in producciones
            if self._altura_produccion(
                p, self.alturas
            ) <= profundidad
        ]

        produccion = random.choice(opciones)

        hijos = [
            self._expandir(hijo, profundidad - 1)
            for hijo in produccion.rhs()
        ]

        return Tree(str(simbolo), hijos)
