import mysql.connector
from conexionBD import conexion, cursor


class Productos:
    def __init__(self, nombre, categoria, precio_venta, stock, stock_minimo,
                 registrado_por, codigo="", precio_costo=0, stock_maximo=999999,
                 id_proveedor=None, descripcion=""):
        self.nombre = nombre
        self.categoria = categoria
        self.precio_venta = precio_venta
        self.stock = stock
        self.stock_minimo = stock_minimo
        self.registrado_por = registrado_por
        self.codigo = codigo
        self.precio_costo = precio_costo
        self.stock_maximo = stock_maximo
        self.id_proveedor = id_proveedor
        self.descripcion = descripcion

    @staticmethod
    def primer_id_libre(ids):
        candidato = 1
        for identificador in ids:
            if identificador < candidato:
                continue
            if identificador > candidato:
                break
            candidato += 1
        return candidato

    @staticmethod
    def liberar_bajas_sin_historial():
        cursor.execute("""DELETE FROM productos
            WHERE activo=0
              AND NOT EXISTS (SELECT 1 FROM movimientos m
                              WHERE m.id_producto=productos.id_producto)
              AND NOT EXISTS (SELECT 1 FROM detalle_pedido d
                              WHERE d.id_producto=productos.id_producto)""")

    def insertar(self):
        if cursor is None: return False
        try:
            # Bloquea los IDs existentes durante la asignación.
            cursor.execute("SELECT id_producto FROM productos ORDER BY id_producto FOR UPDATE")
            cursor.fetchall()
            self.liberar_bajas_sin_historial()
            cursor.execute("SELECT id_producto FROM productos ORDER BY id_producto FOR UPDATE")
            id_producto = self.primer_id_libre(fila[0] for fila in cursor.fetchall())
            cursor.execute("""INSERT INTO productos
                (id_producto,nombre,categoria,precio_venta,stock,stock_minimo,id_usuario_registro,
                 codigo,precio_costo,stock_maximo,id_proveedor,descripcion)
                 VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                 (id_producto,self.nombre,self.categoria,self.precio_venta,self.stock,self.stock_minimo,
                  self.registrado_por,self.codigo,self.precio_costo,self.stock_maximo,
                  self.id_proveedor,self.descripcion))
            conexion.commit()
            return True
        except mysql.connector.Error as error:
            conexion.rollback(); print("Insertar producto:",error); return False

    @staticmethod
    def consultar(busqueda=""):
        if cursor is None: return []
        try:
            patron = "%" + busqueda + "%"
            cursor.execute("""SELECT id_producto,nombre,categoria,precio_venta,stock,stock_minimo
                FROM productos WHERE activo=1 AND (nombre LIKE %s OR categoria LIKE %s
                OR codigo LIKE %s) ORDER BY id_producto""",(patron,patron,patron))
            return cursor.fetchall()
        except mysql.connector.Error as error:
            print("Consultar productos:",error);return []

    @staticmethod
    def buscar(id_producto):
        if cursor is None: return None
        try:
            cursor.execute("""SELECT id_producto,nombre,categoria,precio_venta,stock,stock_minimo,
                codigo,precio_costo,stock_maximo,id_proveedor,descripcion FROM productos
                WHERE id_producto=%s""",(id_producto,))
            return cursor.fetchone()
        except mysql.connector.Error as error:
            print("Buscar producto:",error);return None

    def actualizar(self,id_producto):
        if cursor is None: return False
        try:
            cursor.execute("""UPDATE productos SET nombre=%s,categoria=%s,precio_venta=%s,
                stock_minimo=%s,codigo=%s,precio_costo=%s,stock_maximo=%s,
                id_proveedor=%s,descripcion=%s,id_usuario_modificacion=%s,
                fecha_modificacion=NOW() WHERE id_producto=%s""",
                (self.nombre,self.categoria,self.precio_venta,self.stock_minimo,
                 self.codigo,self.precio_costo,self.stock_maximo,self.id_proveedor,
                 self.descripcion,self.registrado_por,id_producto))
            conexion.commit(); return True
        except mysql.connector.Error as error:
            conexion.rollback();print("Modificar producto:",error);return False

    @staticmethod
    def eliminar(id_producto):
        if cursor is None: return False
        try:
            # Conserva la baja lógica cuando existen movimientos o pedidos.
            cursor.execute("UPDATE productos SET activo=0 WHERE id_producto=%s AND activo=1",(id_producto,))
            eliminado = cursor.rowcount > 0
            if eliminado:
                cursor.execute("""DELETE FROM productos WHERE id_producto=%s
                    AND NOT EXISTS (SELECT 1 FROM movimientos m
                                    WHERE m.id_producto=productos.id_producto)
                    AND NOT EXISTS (SELECT 1 FROM detalle_pedido d
                                    WHERE d.id_producto=productos.id_producto)""",(id_producto,))
            conexion.commit();return eliminado
        except mysql.connector.Error as error:
            conexion.rollback();print("Eliminar producto:",error);return False
