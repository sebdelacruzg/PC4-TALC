import tkinter as tk
from interfaz import InterfazGrafica


def main():

    ventana = tk.Tk()

    aplicacion = InterfazGrafica(ventana)

    ventana.mainloop()


if __name__ == "__main__":
    main()
