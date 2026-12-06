from tkinter import Tk, Frame, messagebox, ttk
from views.pantallas import Vistas
from controllers.app_controller import Controladores
from conexionBD import conexion


class App(Controladores, Vistas):
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("ChuyControl - Inventario")
        self.ventana.geometry("1050x690")
        self.ventana.minsize(900, 620)
        self.azul = "#2563EB"
        self.morado = "#7C3AED"
        self.verde = "#10B981"
        self.texto = "#1E293B"
        self.borde = "#CBD5E1"
        self.fondo = "#FFFFFF"
        self.ventana.configure(bg=self.fondo)
        self.ventana.option_add("*Button.background", self.azul)
        self.ventana.option_add("*Button.foreground", "white")
        self.ventana.option_add("*Button.font", "Arial 10")
        self.ventana.option_add("*Label.font", "Arial 10")
        self.estilos = ttk.Style()
        self.estilos.theme_use("clam")
        self.estilos.configure("Treeview", font=("Arial", 10), rowheight=30,
                               background="white", foreground=self.texto,
                               fieldbackground="white", bordercolor=self.borde)
        self.estilos.configure("Treeview.Heading", font=("Arial", 10, "bold"),
                               background=self.azul, foreground="white")
        self.estilos.map("Treeview.Heading", background=[("active", self.azul)])
        self.usuario_actual = None
        self.contenedor = Frame(ventana, bg=self.fondo)
        self.contenedor.pack(fill="both", expand=True)
        if conexion is None:
            messagebox.showwarning("Base de datos", "Inicia MySQL en XAMPP, revisa conexionBD.py e importa los SQL.")
        self.iniciar_sesion_view()


if __name__ == "__main__":
    ventana = Tk()
    App(ventana)
    ventana.mainloop()
