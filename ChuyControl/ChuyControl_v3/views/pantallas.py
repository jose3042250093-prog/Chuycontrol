from decimal import Decimal, InvalidOperation
from tkinter import Frame, Label, LabelFrame, Entry, Button, messagebox, ttk
from models.usuario import Usuarios
from models.producto import Productos
from models.gestion import Gestion


class Vistas:
    def borrarPantalla(self):
        for widget in self.contenedor.winfo_children(): widget.destroy()
    def boton(self, padre, texto, accion, secundario=False):
        color = self.morado if secundario else self.azul
        return Button(padre, text=texto, command=accion, bg=color, fg="white",
                      activebackground="#60A5FA", activeforeground="white",
                      font=("Arial", 10), relief="flat", padx=12, pady=7,
                      cursor="hand2", borderwidth=0)
    def cabecera(self, titulo):
        self.borrarPantalla()
        encabezado = Frame(self.contenedor, bg=self.azul, height=42)
        encabezado.pack(fill="x")
        Label(encabezado, text="ChuyControl  ·  " + titulo, bg=self.azul,
              fg="white", font=("Arial", 12, "bold")).pack(side="left", padx=18, pady=11)
        barra = Frame(self.contenedor, bg="#EFF6FF")
        barra.pack(fill="x", pady=(0,12))
        botones = [("Inicio",self.inicio_view),("Productos",self.productos_view),
                   ("Proveedores",self.proveedores_view),("Pedidos",self.pedidos_view),
                   ("Movimientos",self.movimientos_view),("Alertas",self.alertas_view),
                   ("Reportes",self.reportes_view)]
        if self.es_admin(): botones.append(("Usuarios",self.usuarios_view))
        for texto, accion in botones:
            self.boton(barra,texto,accion).pack(side="left",padx=3,pady=7)
        self.boton(barra,"Salir",self.cerrar_sesion,True).pack(side="right",padx=8)
        Label(self.contenedor,text=titulo,font=("Arial",18,"bold"),
              fg=self.texto,bg=self.fondo).pack(anchor="w",padx=27,pady=(7,5))
        contenido=Frame(self.contenedor,bg=self.fondo)
        contenido.pack(fill="both",expand=True,padx=27,pady=5)
        return contenido
    def tabla(self, padre, encabezados, filas, alto=13):
        cont=Frame(padre,bg=self.fondo)
        cont.pack(fill="both",expand=True,pady=8)
        tabla=ttk.Treeview(cont,columns=encabezados,show="headings",height=alto)
        for nombre in encabezados:
            tabla.heading(nombre,text=nombre)
            tabla.column(nombre,width=115,anchor="center",stretch=True)
        scroll=ttk.Scrollbar(cont,orient="vertical",command=tabla.yview)
        tabla.configure(yscrollcommand=scroll.set)
        tabla.pack(side="left",fill="both",expand=True)
        scroll.pack(side="right",fill="y")
        for fila in filas: tabla.insert("","end",values=fila)
        return tabla
    def campos(self,padre,nombres,valores=None):
        marco=Frame(padre)
        marco.pack(pady=8)
        resultado={}
        for numero,nombre in enumerate(nombres):
            Label(marco,text=nombre).grid(row=numero,column=0,padx=5,pady=5,sticky="e")
            e=Entry(marco,width=35)
            e.grid(row=numero,column=1,padx=5,pady=5)
            if valores is not None: e.insert(0,str(valores[numero]))
            resultado[nombre]=e
        return resultado
    def iniciar_sesion_view(self):
        self.borrarPantalla()
        encabezado=Frame(self.contenedor,bg=self.azul)
        encabezado.pack(fill="x")
        Label(encabezado,text="ChuyControl - Inicio de sesión",bg=self.azul,
              fg="white",font=("Arial",12,"bold")).pack(anchor="w",padx=20,pady=12)
        Label(self.contenedor,text="INICIO DE SESIÓN",font=("Arial",22,"bold"),
              bg="white",fg=self.texto).pack(pady=(50,16))
        marco=LabelFrame(self.contenedor,text="Acceso al sistema",font=("Arial",12),
                         bg="white",fg=self.texto,padx=35,pady=23)
        marco.pack()
        Label(marco,text="Usuario:",bg="white",fg=self.texto).grid(row=0,column=0,sticky="w",pady=13)
        self.usuario=Entry(marco,width=30,relief="solid",bd=1)
        self.usuario.grid(row=0,column=1,padx=12,pady=13,ipady=5)
        Label(marco,text="Contraseña:",bg="white",fg=self.texto).grid(row=1,column=0,sticky="w",pady=13)
        self.contrasena=Entry(marco,width=30,show="*",relief="solid",bd=1)
        self.contrasena.grid(row=1,column=1,padx=12,pady=13,ipady=5)
        self.boton(marco,"Ingresar",self.iniciar_sesion_controller).grid(row=2,column=0,columnspan=2,pady=22)
        self.usuario.focus()
        self.contrasena.bind("<Return>",lambda evento:self.iniciar_sesion_controller())
    def inicio_view(self):
        if not self.acceso():return
        padre=self.cabecera("Panel principal")
        Label(padre,text="Resumen del inventario",font=("Arial",12),
              fg=self.texto,bg="white").pack(anchor="w",pady=(3,22))
        productos=Productos.consultar()
        movimientos=Gestion.consultar("movimientos")
        datos=[("Productos",len(productos)),
               ("Entradas",sum(1 for m in movimientos if m[2]=="entrada")),
               ("Salidas",sum(1 for m in movimientos if m[2]=="salida"))]
        tarjetas=Frame(padre,bg="white")
        tarjetas.pack(fill="x")
        for titulo,numero in datos:
            tarjeta=LabelFrame(tarjetas,text=titulo,font=("Arial",12,"bold"),
                               bg="white",fg=self.texto,padx=22,pady=14)
            tarjeta.pack(side="left",fill="x",expand=True,padx=(0,18))
            Label(tarjeta,text=str(numero),font=("Arial",22,"bold"),
                  bg="white",fg=self.texto).pack(anchor="w")
        Label(padre,text="Productos con poco inventario",font=("Arial",14,"bold"),
              bg="white",fg=self.texto).pack(anchor="w",pady=(35,8))
        bajos=[(p[1],p[4],"Bajo") for p in productos if p[4]<=p[5]]
        self.tabla(padre,("Producto","Disponibles","Estado"),bajos,7)
    def productos_view(self):
        if not self.acceso():return
        padre=self.cabecera("Gestión de productos")
        botones=Frame(padre);botones.pack(fill="x")
        Label(botones,text="Buscar por nombre o categoría:").pack(side="left")
        buscar=Entry(botones,width=25);buscar.pack(side="left",padx=5)
        tabla=self.tabla(padre,("ID","Nombre","Categoría","Precio","Stock","Mínimo"),Productos.consultar())
        def actualizar():
            tabla.delete(*tabla.get_children())
            for fila in Productos.consultar(buscar.get().strip()): tabla.insert("","end",values=fila)
        Button(botones,text="Buscar",command=actualizar).pack(side="left")
        Button(botones,text="Ver todos",command=lambda:(buscar.delete(0,"end"),actualizar())).pack(side="left",padx=4)
        if self.es_admin():
            acciones=Frame(padre);acciones.pack(pady=8)
            Button(acciones,text="Agregar",command=self.insertar_producto_view).pack(side="left",padx=5)
            Button(acciones,text="Modificar",command=lambda:self.producto_seleccionado(tabla,"modificar")).pack(side="left",padx=5)
            Button(acciones,text="Eliminar",command=lambda:self.producto_seleccionado(tabla,"eliminar")).pack(side="left",padx=5)
    def formulario_producto(self, id_producto=None):
        if not self.acceso(admin=True):return
        datos=Productos.buscar(id_producto) if id_producto else None
        padre=self.cabecera("Modificar producto" if datos else "Agregar producto")
        cuadro=LabelFrame(padre,text="Datos del producto",font=("Arial",12,"bold"),
                          bg="white",fg=self.texto,padx=15,pady=17)
        cuadro.pack(fill="x",pady=10)
        nombres=["Código / SKU","Nombre","Categoría","Precio costo","Precio venta",
                 "Proveedor (ID)","Cantidad actual","Stock mínimo","Stock máximo","Descripción"]
        valores=[datos[6],datos[1],datos[2],datos[7],datos[3],datos[9] or "",
                 datos[4],datos[5],datos[8],datos[10] or ""] if datos else ["","","","0","0","","0","0","999999",""]
        entradas={}
        proveedores=Gestion.consultar("proveedores_todos")
        opciones_proveedor={"Sin proveedor": None}
        for identificador,nombre,activo in proveedores:
            opciones_proveedor[f"{identificador} - {nombre}" + (" (inactivo)" if not activo else "")]=identificador
        if datos and datos[9] is not None and datos[9] not in opciones_proveedor.values():
            opciones_proveedor[f"{datos[9]} - Proveedor actual"]=datos[9]
        proveedores_activos={fila[0] for fila in proveedores if fila[2]}
        for i,nombre in enumerate(nombres):
            columna=i%3;fila=i//3
            bloque=Frame(cuadro,bg="white")
            bloque.grid(row=fila,column=columna,sticky="ew",padx=9,pady=8)
            Label(bloque,text=nombre,bg="white",fg=self.texto,
                  font=("Arial",10)).pack(anchor="w",pady=(0,5))
            if nombre=="Proveedor (ID)":
                entrada=ttk.Combobox(bloque,values=list(opciones_proveedor),state="readonly",width=27)
                actual=datos[9] if datos else None
                entrada.set(next((etiqueta for etiqueta,identificador in opciones_proveedor.items() if identificador==actual),"Sin proveedor"))
            else:
                entrada=Entry(bloque,width=29,bd=1,relief="solid",font=("Arial",10))
                entrada.insert(0,str(valores[i] if valores[i] is not None else ""))
            entrada.pack(ipady=7)
            if datos and nombre=="Cantidad actual": entrada.configure(state="disabled")
            entradas[nombre]=entrada
        def guardar():
            try:
                v={k:e.get().strip() for k,e in entradas.items()}
                if not all(v[k] for k in ["Código / SKU","Nombre","Categoría"]):
                    raise ValueError("Ingresa el código, nombre y categoría")
                costo=self.leer_precio(v["Precio costo"])
                venta=self.leer_precio(v["Precio venta"])
                stock=datos[4] if datos else self.leer_numero(v["Cantidad actual"],"Cantidad")
                minimo=self.leer_numero(v["Stock mínimo"],"Mínimo")
                maximo=self.leer_numero(v["Stock máximo"],"Máximo")
                if minimo>maximo or stock>maximo: raise ValueError("Revisa los límites del stock")
                proveedor=opciones_proveedor[v["Proveedor (ID)"]]
                if proveedor is not None and proveedor not in proveedores_activos and not (datos and proveedor==datos[9]):
                    raise ValueError("Selecciona un proveedor activo")
                producto=Productos(v["Nombre"],v["Categoría"],venta,stock,minimo,
                    self.usuario_actual["id"],v["Código / SKU"],costo,maximo,proveedor,v["Descripción"])
                correcto=producto.actualizar(id_producto) if datos else producto.insertar()
                if correcto:
                    messagebox.showinfo("Productos","Producto guardado correctamente")
                    self.productos_view()
                else: self.avisar(False)
            except ValueError as error: messagebox.showerror("Datos",str(error))
        acciones=Frame(padre,bg="white");acciones.pack(anchor="w",pady=13)
        self.boton(acciones,"Guardar producto",guardar).pack(side="left",padx=5)
        self.boton(acciones,"Cancelar / regresar",self.productos_view,True).pack(side="left",padx=5)
        if datos: Label(padre,text="Para cambiar el stock usa Movimientos.",bg="white").pack(anchor="w")
    def insertar_producto_view(self):
        self.formulario_producto()
    def modificar_producto_view(self,id_producto):
        self.formulario_producto(id_producto)
    def movimientos_view(self):
        if not self.acceso():return
        padre=self.cabecera("Movimientos de inventario")
        Label(padre,text="Historial de movimientos").pack()
        self.tabla(padre,("ID","Producto","Tipo","Cantidad","Fecha","Usuario"),Gestion.consultar("movimientos"),10)
        if self.es_admin(): Button(padre,text="Registrar entrada o salida",command=self.registrar_movimiento_view).pack(pady=6)
    def registrar_movimiento_view(self):
        if not self.acceso(admin=True):return
        padre=self.cabecera("REGISTRAR MOVIMIENTO")
        productos=Productos.consultar()
        if not productos:
            Label(padre,text="Primero registra un producto.").pack();return
        Label(padre,text="Producto").pack()
        lista=[str(p[0])+" - "+p[1]+" (stock: "+str(p[4])+")" for p in productos]
        combo=ttk.Combobox(padre,values=lista,state="readonly",width=48)
        combo.pack(pady=5);combo.current(0)
        Label(padre,text="Tipo").pack()
        tipo=ttk.Combobox(padre,values=["Entrada","Salida"],state="readonly",width=15)
        tipo.pack(pady=5);tipo.current(0)
        Label(padre,text="Cantidad").pack()
        cantidad=Entry(padre,width=20);cantidad.pack(pady=5)
        def guardar():
            try: n=self.leer_numero(cantidad.get(),"Cantidad",1)
            except ValueError as error: messagebox.showerror("Datos",str(error));return
            id_producto=productos[combo.current()][0]
            correcto,mensaje=Gestion.movimiento(id_producto,tipo.get(),n,self.usuario_actual["id"])
            if correcto: messagebox.showinfo("Correcto",mensaje);self.movimientos_view()
            else: messagebox.showerror("Error",mensaje)
        Button(padre,text="Guardar movimiento",command=guardar).pack(pady=10)
        Button(padre,text="Regresar",command=self.movimientos_view).pack()
    def proveedores_view(self):
        if not self.acceso():return
        padre=self.cabecera("PROVEEDORES")
        tabla=self.tabla(padre,("ID","Nombre","Teléfono","Correo"),Gestion.consultar("proveedores"))
        if self.es_admin():
            botones=Frame(padre);botones.pack(pady=8)
            Button(botones,text="Agregar",command=self.agregar_proveedor_view).pack(side="left",padx=4)
            Button(botones,text="Modificar",command=lambda:self.seleccion_proveedor(tabla,"modificar")).pack(side="left",padx=4)
            Button(botones,text="Eliminar",command=lambda:self.seleccion_proveedor(tabla,"eliminar")).pack(side="left",padx=4)
    def agregar_proveedor_view(self,datos=None):
        if not self.acceso(admin=True):return
        padre=self.cabecera("MODIFICAR PROVEEDOR" if datos else "AGREGAR PROVEEDOR")
        campos=self.campos(padre,["Nombre","Teléfono","Correo"],datos[1:] if datos else None)
        def guardar():
            nombre=campos["Nombre"].get().strip()
            if not nombre:messagebox.showerror("Datos","El nombre es obligatorio");return
            ok=Gestion.guardar_proveedor(nombre,campos["Teléfono"].get().strip(),campos["Correo"].get().strip(),int(datos[0]) if datos else None)
            if ok:self.avisar(True,"Proveedor guardado");self.proveedores_view()
            else:self.avisar(False)
        Button(padre,text="Guardar",command=guardar).pack(pady=5)
        Button(padre,text="Regresar",command=self.proveedores_view).pack()
    def pedidos_view(self):
        if not self.acceso():return
        padre=self.cabecera("PEDIDOS")
        tabla=self.tabla(padre,("ID","Producto","Cantidad","Estado","Fecha","Días retraso"),Gestion.consultar("pedidos"))
        if self.es_admin():
            botones=Frame(padre);botones.pack(pady=8)
            Button(botones,text="Nuevo pedido",command=self.agregar_pedido_view).pack(side="left",padx=4)
            Button(botones,text="Modificar pedido",command=lambda:self.seleccion_pedido(tabla,"modificar")).pack(side="left",padx=4)
            Button(botones,text="Eliminar pedido",command=lambda:self.seleccion_pedido(tabla,"eliminar")).pack(side="left",padx=4)
    def agregar_pedido_view(self,datos=None):
        if not self.acceso(admin=True):return
        padre=self.cabecera("MODIFICAR PEDIDO" if datos else "AGREGAR PEDIDO")
        productos=Productos.consultar()
        if not productos:Label(padre,text="Primero registra un producto.").pack();return
        Label(padre,text="Producto").pack()
        lista=[str(p[0])+" - "+p[1] for p in productos]
        producto=ttk.Combobox(padre,values=lista,state="readonly",width=40);producto.pack(pady=5);producto.current(0)
        if datos:
            for i,p in enumerate(productos):
                if p[1]==datos[1]:producto.current(i);break
        campos=self.campos(padre,["Cantidad","Días retraso"],[datos[2],datos[5]] if datos else None)
        Label(padre,text="Estado").pack()
        estados=["Pendiente","En proceso","Enviado","Retrasado","Entregado","Cancelado"]
        estado=ttk.Combobox(padre,values=estados,state="readonly");estado.pack(pady=5)
        estado.set({"creado":"Pendiente","en_proceso":"En proceso","entregado":"Entregado","cancelado":"Cancelado","enviado":"Enviado","retrasado":"Retrasado"}.get(datos[3],datos[3]) if datos else "Pendiente")
        def guardar():
            try:
                cantidad=self.leer_numero(campos["Cantidad"].get(),"Cantidad",1)
                retraso=self.leer_numero(campos["Días retraso"].get(),"Días retraso")
            except ValueError as error:messagebox.showerror("Datos",str(error));return
            ok=Gestion.guardar_pedido(productos[producto.current()][0],cantidad,estado.get(),retraso,self.usuario_actual["id"],int(datos[0]) if datos else None)
            if ok:self.avisar(True,"Pedido guardado");self.pedidos_view()
            else:messagebox.showerror("Pedido","Comprueba que el producto tenga un proveedor asignado.")
        Button(padre,text="Guardar",command=guardar).pack(pady=8)
        Button(padre,text="Regresar",command=self.pedidos_view).pack()
    def alertas_view(self):
        if not self.acceso():return
        padre=self.cabecera("ALERTAS DE EXISTENCIAS")
        bajos=[(p[0],p[1],p[4],p[5]) for p in Productos.consultar() if p[4]<=p[5]]
        Label(padre,text="Productos con stock menor o igual al mínimo: "+str(len(bajos))).pack()
        self.tabla(padre,("ID","Producto","Stock","Stock mínimo"),bajos)
    def reportes_view(self):
        if not self.acceso():return
        padre=self.cabecera("Reporte general de inventario")
        productos=Productos.consultar()
        movimientos=Gestion.consultar("movimientos")
        pedidos=Gestion.consultar("pedidos")
        for texto in ["Productos registrados: "+str(len(productos)),
                      "Unidades en inventario: "+str(sum(p[4] for p in productos)),
                      "Productos con stock bajo: "+str(sum(p[4]<=p[5] for p in productos)),
                      "Movimientos registrados: "+str(len(movimientos)),
                      "Pedidos registrados: "+str(len(pedidos))]:
            Label(padre,text=texto).pack(anchor="w",pady=5)
        Label(padre,text="Inventario actual").pack(pady=8)
        self.tabla(padre,("ID","Producto","Categoría","Precio","Stock","Mínimo"),productos,8)
    def usuarios_view(self):
        if not self.acceso(admin=True):return
        padre=self.cabecera("USUARIOS")
        tabla=self.tabla(padre,("ID","Usuario","Rol","Activo"),Gestion.consultar("usuarios"))
        botones=Frame(padre);botones.pack(pady=8)
        Button(botones,text="Agregar usuario",command=self.agregar_usuario_view).pack(side="left",padx=4)
        Button(botones,text="Activar",command=lambda:self.estado_usuario(tabla,1)).pack(side="left",padx=4)
        Button(botones,text="Desactivar",command=lambda:self.estado_usuario(tabla,0)).pack(side="left",padx=4)
        Button(botones,text="Eliminar",command=lambda:self.eliminar_usuario_controller(tabla)).pack(side="left",padx=4)
    def agregar_usuario_view(self):
        if not self.acceso(admin=True):return
        padre=self.cabecera("AGREGAR USUARIO")
        campos=self.campos(padre,["Usuario","Contraseña"])
        campos["Contraseña"].config(show="*")
        Label(padre,text="Rol").pack()
        rol=ttk.Combobox(padre,values=["empleado","administrador"],state="readonly");rol.pack(pady=5);rol.current(0)
        def guardar():
            nombre=campos["Usuario"].get().strip();clave=campos["Contraseña"].get()
            if not nombre or len(clave)<8:messagebox.showerror("Datos","Ingresa usuario y contraseña de mínimo 8 caracteres");return
            if Gestion.guardar_usuario(nombre,clave,rol.get()):self.avisar(True,"Usuario creado");self.usuarios_view()
            else:self.avisar(False)
        Button(padre,text="Guardar",command=guardar).pack(pady=8)
        Button(padre,text="Regresar",command=self.usuarios_view).pack()
