from decimal import Decimal, InvalidOperation
from tkinter import Frame, Label, LabelFrame, Entry, Button, messagebox, ttk
from models.usuario import Usuarios
from models.producto import Productos
from models.gestion import Gestion


class Controladores:
    def es_admin(self):
        return self.usuario_actual is not None and self.usuario_actual["rol"] == "administrador"
    def acceso(self,admin=False):
        if self.usuario_actual is None:
            self.iniciar_sesion_view();return False
        if admin and not self.es_admin():
            messagebox.showwarning("Permisos","Acceso exclusivo del administrador.");return False
        return True
    def leer_numero(self,valor,nombre,minimo=0):
        try:
            n=int(valor)
            if n<minimo: raise ValueError
            return n
        except ValueError:
            raise ValueError(nombre+" debe ser un número entero mayor o igual a "+str(minimo))
    def leer_precio(self,valor):
        try:
            n=Decimal(valor)
            if not n.is_finite() or n<0 or n.as_tuple().exponent < -2: raise ValueError
            return n
        except (InvalidOperation,ValueError):
            raise ValueError("El precio debe ser positivo y tener máximo 2 decimales")
    def avisar(self,correcto,exito="Acción realizada"):
        if correcto: messagebox.showinfo("Correcto",exito)
        else: messagebox.showerror("Error","No se pudo realizar la acción. Revisa la conexión o los registros relacionados.")
    def iniciar_sesion_controller(self):
        if not self.usuario.get().strip() or not self.contrasena.get():
            messagebox.showwarning("Datos","Ingresa usuario y contraseña");return
        respuesta=Usuarios.iniciar_sesion(self.usuario.get().strip(),self.contrasena.get())
        if respuesta:
            self.usuario_actual=respuesta;self.inicio_view()
        else: messagebox.showerror("Acceso","Usuario o contraseña incorrectos")
    def cerrar_sesion(self):
        self.usuario_actual=None;self.iniciar_sesion_view()
    def producto_seleccionado(self,tabla,accion):
        seleccion=tabla.selection()
        if not seleccion:
            messagebox.showwarning("Seleccionar","Selecciona un producto de la tabla");return
        id_producto=int(tabla.item(seleccion[0],"values")[0])
        if accion=="modificar": self.modificar_producto_view(id_producto)
        elif messagebox.askyesno("Confirmar","¿Dar de baja este producto del catálogo?"):
            self.avisar(Productos.eliminar(id_producto),"Producto eliminado");self.productos_view()
    def seleccion_proveedor(self,tabla,accion):
        seleccion=tabla.selection()
        if not seleccion: messagebox.showwarning("Seleccionar","Selecciona un proveedor");return
        datos=tabla.item(seleccion[0],"values")
        if accion=="modificar":self.agregar_proveedor_view(datos)
        elif messagebox.askyesno("Confirmar","¿Eliminar proveedor seleccionado?"):
            self.avisar(Gestion.eliminar_proveedor(int(datos[0])),"Proveedor eliminado");self.proveedores_view()
    def seleccion_pedido(self,tabla,accion):
        seleccion=tabla.selection()
        if not seleccion:messagebox.showwarning("Seleccionar","Selecciona un pedido");return
        datos=tabla.item(seleccion[0],"values")
        if accion=="modificar":self.agregar_pedido_view(datos)
        elif messagebox.askyesno("Confirmar","¿Eliminar este pedido?"):
            self.avisar(Gestion.eliminar_pedido(int(datos[0])),"Pedido eliminado");self.pedidos_view()
    def estado_usuario(self,tabla,activo):
        seleccion=tabla.selection()
        if not seleccion:messagebox.showwarning("Seleccionar","Selecciona un usuario");return
        id_usuario=int(tabla.item(seleccion[0],"values")[0])
        if id_usuario==self.usuario_actual["id"] and activo==0:
            messagebox.showwarning("Usuarios","No puedes desactivar tu propia sesión");return
        if not messagebox.askyesno("Confirmar","¿Cambiar el estado de este usuario?"):return
        self.avisar(Gestion.cambiar_estado_usuario(id_usuario,activo),"Estado actualizado");self.usuarios_view()

    def eliminar_usuario_controller(self,tabla):
        seleccion=tabla.selection()
        if not seleccion:
            messagebox.showwarning("Usuarios","Selecciona un usuario");return
        datos=tabla.item(seleccion[0],"values")
        id_usuario=int(datos[0])
        if id_usuario==self.usuario_actual["id"] or int(datos[3])!=0:
            messagebox.showwarning("Usuarios","Primero desactiva el usuario. No puedes eliminar tu propia sesión.");return
        if not messagebox.askyesno("Confirmar","¿Eliminar definitivamente este usuario sin historial?"):return
        if Gestion.eliminar_usuario(id_usuario):
            self.avisar(True,"Usuario eliminado");self.usuarios_view()
        else:
            messagebox.showerror("Usuarios","No se puede eliminar un usuario con historial relacionado o sin conexión.")
