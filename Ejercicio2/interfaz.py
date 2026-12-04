import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
from pathlib import Path
from gramatica import Gramatica
from simplificador import SimplificadorGramatica


class InterfazGrafica:

    def __init__(self, ventana: tk.Tk):

        self.ventana = ventana

        self.original = None
        self.intermedia = None
        self.final = None

        self.estado = tk.StringVar(
            master=ventana,
            value="Seleccione una gramática."
        )

        self.archivo = tk.StringVar(
            master=ventana,
            value="Ningún archivo"
        )

        self.ventana.title("Simplificador de gramáticas")
        self.ventana.geometry("1100x620")
        self.ventana.minsize(800, 450)

        self._crear_componentes()

    def _crear_componentes(self):

        marco = ttk.Frame(self.ventana, padding=15)
        marco.pack(fill="both", expand=True)

        ttk.Label(
            marco,
            text="Eliminación de símbolos inútiles",
            font=("Arial", 18, "bold")
        ).pack(pady=(0, 15))

        barra = ttk.Frame(marco)
        barra.pack(fill="x", pady=(0, 12))

        ttk.Button(
            barra,
            text="Leer Gramática",
            command=self.leer_gramatica
        ).pack(side="left", padx=(0, 8))

        self.btn_simplificar = ttk.Button(
            barra,
            text="Simplificar Gramática",
            command=self.simplificar_gramatica,
            state="disabled"
        )

        self.btn_simplificar.pack(side="left")

        ttk.Label(
            barra,
            textvariable=self.archivo
        ).pack(side="right")

        paneles = ttk.Frame(marco)
        paneles.pack(fill="both", expand=True)

        paneles.rowconfigure(0, weight=1)

        self.textos = []
        self.resumenes = []

        titulos = (
            "1. Gramática original",
            "2. Sin no generativos",
            "3. Sin no alcanzables"
        )

        for columna, titulo in enumerate(titulos):

            paneles.columnconfigure(
                columna,
                weight=1,
                uniform="panel"
            )

            panel = ttk.LabelFrame(
                paneles,
                text=titulo,
                padding=8
            )

            panel.grid(
                row=0,
                column=columna,
                sticky="nsew",
                padx=4
            )

            texto = ScrolledText(
                panel,
                width=1,
                height=12,
                wrap="word",
                font=("Consolas", 11),
                state="disabled"
            )

            texto.pack(fill="both", expand=True)

            resumen = tk.StringVar(
                master=self.ventana,
                value="Sin resultados."
            )

            etiqueta = ttk.Label(
                panel,
                textvariable=resumen,
                justify="left",
                wraplength=240
            )

            etiqueta.pack(
                fill="x",
                pady=(8, 0)
            )

            etiqueta.bind(
                "<Configure>",
                lambda evento, e=etiqueta: e.configure(
                    wraplength=max(1, evento.width)
                )
            )

            self.textos.append(texto)
            self.resumenes.append(resumen)

        ttk.Separator(marco).pack(
            fill="x",
            pady=10
        )

        ttk.Label(
            marco,
            textvariable=self.estado,
            wraplength=750
        ).pack(fill="x")

    def _mostrar_gramatica(self, indice, gramatica=None):

        texto = self.textos[indice]

        texto.config(state="normal")

        texto.delete("1.0", tk.END)

        if gramatica is not None:

            contenido = json.dumps(
                gramatica.obtener_cuadrupla(),
                indent=4,
                ensure_ascii=False
            )

            texto.insert("1.0", contenido)

        texto.config(state="disabled")

    @staticmethod
    def _resumen_eliminacion(anterior, actual):

        variables = (
            anterior.noterminales - actual.noterminales
        )

        terminales = (
            anterior.terminales - actual.terminales
        )

        cantidad = (
            len(anterior.reglas) - len(actual.reglas)
        )

        v = ", ".join(
            sorted(str(s) for s in variables)
        ) or "Ninguno"

        t = ", ".join(
            sorted(terminales)
        ) or "Ninguno"

        return (
            f"No terminales eliminados: {v}\n"
            f"Terminales eliminados: {t}\n"
            f"Producciones eliminadas: {cantidad}"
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
            original = Gramatica.desde_archivo(ruta)

        except (OSError, ValueError) as error:

            messagebox.showerror(
                "Error de lectura",
                str(error),
                parent=self.ventana
            )

            return

        self.original = original
        self.intermedia = None
        self.final = None

        self.archivo.set(Path(ruta).name)

        self._mostrar_gramatica(0, original)
        self._mostrar_gramatica(1)
        self._mostrar_gramatica(2)

        self.resumenes[0].set(
            f"No terminales: {len(original.noterminales)}\n"
            f"Terminales: {len(original.terminales)}\n"
            f"Producciones: {len(original.reglas)}"
        )

        self.resumenes[1].set(
            "Pendiente de simplificación."
        )

        self.resumenes[2].set(
            "Pendiente de simplificación."
        )

        self.btn_simplificar.config(state="normal")

        self.estado.set(
            "Gramática cargada correctamente."
        )

    def simplificar_gramatica(self):

        if self.original is None:
            return

        simplificador = SimplificadorGramatica(
            self.original
        )

        self.intermedia, self.final = (
            simplificador.simplificar()
        )

        self._mostrar_gramatica(1, self.intermedia)

        self._mostrar_gramatica(2, self.final)

        self.resumenes[1].set(
            self._resumen_eliminacion(
                self.original,
                self.intermedia
            )
        )

        self.resumenes[2].set(
            self._resumen_eliminacion(
                self.intermedia,
                self.final
            )
        )

        if not self.final.reglas:

            self.estado.set(
                "Lenguaje vacío: ∅. Se conserva el "
                "símbolo inicial sin producciones."
            )

        else:

            self.estado.set(
                "Gramática simplificada correctamente. "
            )
