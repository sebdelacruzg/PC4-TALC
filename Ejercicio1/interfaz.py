import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from nltk import Tree
from nltk.draw.tree import TreeWidget
from nltk.draw.util import CanvasFrame
from gramatica import Gramatica
from generador import GeneradorCadenas


class InterfazGrafica:

    def __init__(self, ventana: tk.Tk):

        self.ventana = ventana
        self.gramatica = None
        self.generador = None
        self.arbol = None

        self.cadena = tk.StringVar(master=ventana)

        self.estado = tk.StringVar(
            master=ventana,
            value="Seleccione una gramática."
        )

        self.ventana.title("Generador de cadenas")
        self.ventana.geometry("600x330")
        self.ventana.minsize(560, 300)

        self._crear_componentes()

    def _crear_componentes(self):

        marco = ttk.Frame(self.ventana, padding=25)

        marco.pack(fill="both", expand=True)

        marco.columnconfigure(1, weight=1)

        ttk.Label(
            marco,
            text="Generador de cadenas GLC",
            font=("Arial", 16, "bold")
        ).grid(
            row=0,
            column=0,
            columnspan=2,
            pady=(0, 25)
        )

        ttk.Button(
            marco,
            text="Leer Gramática",
            command=self.leer_gramatica
        ).grid(
            row=1,
            column=0,
            sticky="ew",
            pady=8
        )

        self.btn_generar = ttk.Button(
            marco,
            text="Generar Cadena",
            command=self.generar_cadena,
            state="disabled"
        )

        self.btn_generar.grid(
            row=2,
            column=0,
            sticky="ew",
            pady=8
        )

        self.btn_arbol = ttk.Button(
            marco,
            text="Árbol de Derivación",
            command=self.mostrar_arbol,
            state="disabled"
        )

        self.btn_arbol.grid(
            row=3,
            column=0,
            sticky="ew",
            pady=8
        )

        ttk.Label(
            marco,
            text="Cadena generada:"
        ).grid(
            row=1,
            column=1,
            sticky="sw",
            padx=(25, 0)
        )

        ttk.Entry(
            marco,
            textvariable=self.cadena,
            state="readonly",
            font=("Arial", 13)
        ).grid(
            row=2,
            column=1,
            sticky="ew",
            padx=(25, 0)
        )

        ttk.Separator(marco).grid(
            row=4,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(18, 8)
        )

        ttk.Label(
            marco,
            textvariable=self.estado,
            wraplength=500
        ).grid(
            row=5,
            column=0,
            columnspan=2,
            sticky="w"
        )

    def leer_gramatica(self):

        ruta = filedialog.askopenfilename(
            parent=self.ventana,
            title="Seleccionar gramática",
            filetypes=[
                ("Archivos de texto", "*.txt"),
                ("Todos los archivos", "*.*")
            ]
        )

        if not ruta:
            return

        try:
            gramatica = Gramatica.desde_archivo(ruta)
            generador = GeneradorCadenas(gramatica)

        except (OSError, ValueError) as error:

            messagebox.showerror(
                "Error de lectura",
                str(error),
                parent=self.ventana
            )

            return

        self.gramatica = gramatica
        self.generador = generador
        self.arbol = None

        self.cadena.set("")

        self.btn_generar.config(state="normal")
        self.btn_arbol.config(state="disabled")

        self.estado.set(
            f"Gramática cargada: {Path(ruta).name}"
        )

    def generar_cadena(self):

        if self.generador is None:
            return

        try:
            cadena, arbol = self.generador.generar()

        except ValueError as error:

            messagebox.showerror(
                "Error de generación",
                str(error),
                parent=self.ventana
            )

            return

        self.arbol = arbol

        self.cadena.set(cadena if cadena else "ε")

        self.btn_arbol.config(state="normal")

        self.estado.set("Cadena generada correctamente.")

    @staticmethod
    def _arbol_visual(nodo):

        if not isinstance(nodo, Tree):
            return nodo

        hijos = [
            InterfazGrafica._arbol_visual(hijo)
            for hijo in nodo
        ]

        return Tree(nodo.label(), hijos or ["ε"])

    def mostrar_arbol(self):

        if self.arbol is None:
            return

        ventana_arbol = tk.Toplevel(self.ventana)

        ventana_arbol.title("Árbol de derivación")
        ventana_arbol.geometry("700x500")

        ttk.Label(
            ventana_arbol,
            text=f"Cadena: {self.cadena.get()}",
            font=("Arial", 13, "bold")
        ).pack(pady=10)

        lienzo = CanvasFrame(
            ventana_arbol,
            background="white"
        )

        lienzo.pack(fill="both", expand=True)

        arbol_visual = self._arbol_visual(self.arbol)

        dibujo = TreeWidget(
            lienzo.canvas(),
            arbol_visual
        )

        lienzo.add_widget(dibujo, 20, 20)
