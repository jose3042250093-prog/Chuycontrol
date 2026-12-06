"""Consultas sencillas para las pantallas adicionales de ChuyControl v2."""
import mysql.connector
import bcrypt
from conexionBD import conexion, cursor


class Gestion:
    @staticmethod
    def consultar(tabla):
        if cursor is None: return []
        consultas = {
            "proveedores_todos": "SELECT id_proveedor,nombre,activo FROM proveedores ORDER BY id_proveedor",
            "proveedores": "SELECT id_proveedor,nombre,telefono,correo FROM proveedores WHERE activo=1 ORDER BY id_proveedor",
            "movimientos": "SELECT m.id_movimiento,p.nombre,m.tipo,m.cantidad,m.fecha,u.usuario FROM movimientos m JOIN productos p ON p.id_producto=m.id_producto JOIN usuarios u ON u.id_usuario=m.id_usuario ORDER BY m.fecha DESC,m.id_movimiento DESC",
            "pedidos": "SELECT pe.id_pedido,p.nombre,d.cantidad,CASE pe.estado WHEN 'creado' THEN 'Pendiente' WHEN 'en_proceso' THEN 'En proceso' WHEN 'enviado' THEN 'Enviado' WHEN 'retrasado' THEN 'Retrasado' WHEN 'entregado' THEN 'Entregado' WHEN 'cancelado' THEN 'Cancelado' ELSE pe.estado END,pe.fecha_pedido,pe.dias_retraso FROM pedidos pe JOIN detalle_pedido d ON d.id_pedido=pe.id_pedido JOIN productos p ON p.id_producto=d.id_producto ORDER BY pe.fecha_pedido DESC,pe.id_pedido DESC",
            "usuarios": "SELECT id_usuario,usuario,rol,activo FROM usuarios ORDER BY id_usuario",
        }
        if tabla not in consultas: return []
        try:
            cursor.execute(consultas[tabla]); return cursor.fetchall()
        except mysql.connector.Error as error:
            print("Consultar",tabla,error);return []

    @staticmethod
    def liberar_proveedores_sin_historial():
        # Conserva proveedores vinculados a productos o pedidos.
        cursor.execute("""DELETE FROM proveedores WHERE activo=0
            AND NOT EXISTS (SELECT 1 FROM productos p
                            WHERE p.id_proveedor=proveedores.id_proveedor)
            AND NOT EXISTS (SELECT 1 FROM pedidos pe
                            WHERE pe.id_proveedor=proveedores.id_proveedor)""")

    @staticmethod
    def guardar_proveedor(nombre, telefono, correo, id_proveedor=None):
        if cursor is None: return False
        try:
            if id_proveedor is None:
                cursor.execute("SELECT id_proveedor FROM proveedores ORDER BY id_proveedor FOR UPDATE")
                cursor.fetchall()
                Gestion.liberar_proveedores_sin_historial()
                cursor.execute("SELECT id_proveedor FROM proveedores ORDER BY id_proveedor FOR UPDATE")
                candidato = 1
                for (identificador,) in cursor.fetchall():
                    if identificador > candidato:
                        break
                    if identificador == candidato:
                        candidato += 1
                cursor.execute("INSERT INTO proveedores(id_proveedor,nombre,telefono,correo) VALUES(%s,%s,%s,%s)",
                               (candidato,nombre,telefono,correo))
            else:
                cursor.execute("UPDATE proveedores SET nombre=%s,telefono=%s,correo=%s WHERE id_proveedor=%s",(nombre,telefono,correo,id_proveedor))
                if cursor.rowcount != 1: conexion.rollback(); return False
            conexion.commit();return True
        except mysql.connector.Error as error:
            conexion.rollback();print("Guardar proveedor:",error);return False

    @staticmethod
    def eliminar_proveedor(id_proveedor):
        if cursor is None: return False
        try:
            cursor.execute("UPDATE proveedores SET activo=0 WHERE id_proveedor=%s AND activo=1",(id_proveedor,))
            if cursor.rowcount != 1: conexion.rollback(); return False
            Gestion.liberar_proveedores_sin_historial()
            conexion.commit();return True
        except mysql.connector.Error as error:
            conexion.rollback();print("Eliminar proveedor:",error);return False

    @staticmethod
    def primer_id_libre(tabla):
        consultas = {
            "pedidos": "SELECT id_pedido FROM pedidos ORDER BY id_pedido FOR UPDATE",
            "movimientos": "SELECT id_movimiento FROM movimientos ORDER BY id_movimiento FOR UPDATE",
        }
        cursor.execute(consultas[tabla])
        candidato = 1
        for (identificador,) in cursor.fetchall():
            if identificador > candidato:
                break
            if identificador == candidato:
                candidato += 1
        return candidato

    @staticmethod
    def movimiento(id_producto,tipo,cantidad,id_usuario):
        if cursor is None: return False, "Sin conexión a MySQL"
        try:
            # Cierra cualquier transacción de lectura anterior antes de bloquear el producto.
            if conexion.in_transaction:
                conexion.rollback()
            conexion.start_transaction()
            cursor.execute("SELECT stock FROM productos WHERE id_producto=%s FOR UPDATE",(id_producto,))
            fila=cursor.fetchone()
            if fila is None:
                conexion.rollback();return False,"Producto inexistente"
            nuevo=fila[0]+cantidad if tipo.lower()=="entrada" else fila[0]-cantidad
            if nuevo < 0:
                conexion.rollback();return False,"No hay existencias suficientes"
            cursor.execute("UPDATE productos SET stock=%s WHERE id_producto=%s",(nuevo,id_producto))
            id_movimiento = Gestion.primer_id_libre("movimientos")
            cursor.execute("INSERT INTO movimientos(id_movimiento,id_producto,id_usuario,tipo,cantidad,stock_anterior,stock_posterior) VALUES(%s,%s,%s,%s,%s,%s,%s)",(id_movimiento,id_producto,id_usuario,tipo.lower(),cantidad,fila[0],nuevo))
            conexion.commit();return True,"Movimiento registrado"
        except mysql.connector.Error as error:
            conexion.rollback();print("Movimiento:",error);return False,"No fue posible guardar el movimiento"

    @staticmethod
    def guardar_pedido(id_producto,cantidad,estado,dias_retraso,id_usuario,id_pedido=None):
        if cursor is None: return False
        try:
            if conexion.in_transaction:
                conexion.rollback()
            conexion.start_transaction()
            # Un pedido de proveedor contiene sus productos en detalle_pedido.
            cursor.execute("SELECT id_proveedor,precio_costo FROM productos WHERE id_producto=%s",(id_producto,))
            producto=cursor.fetchone()
            if not producto or producto[0] is None:
                conexion.rollback()
                print("Asigna un proveedor al producto antes de crear el pedido")
                return False
            estados={"Pendiente":"creado","En proceso":"en_proceso","Entregado":"entregado","Cancelado":"cancelado","Enviado":"enviado","Retrasado":"retrasado"}
            estado_bd=estados.get(estado,estado)
            if id_pedido is None:
                id_pedido = Gestion.primer_id_libre("pedidos")
                cursor.execute("""INSERT INTO pedidos(id_pedido,id_proveedor,id_usuario,fecha_pedido,estado,dias_retraso)
                    VALUES(%s,%s,%s,CURDATE(),%s,%s)""",(id_pedido,producto[0],id_usuario,estado_bd,dias_retraso))
            else:
                cursor.execute("UPDATE pedidos SET id_proveedor=%s,estado=%s,dias_retraso=%s WHERE id_pedido=%s",
                               (producto[0],estado_bd,dias_retraso,id_pedido))
                cursor.execute("DELETE FROM detalle_pedido WHERE id_pedido=%s",(id_pedido,))
            cursor.execute("""INSERT INTO detalle_pedido(id_pedido,id_producto,cantidad,precio_unitario)
                            VALUES(%s,%s,%s,%s)""",(id_pedido,id_producto,cantidad,producto[1]))
            conexion.commit();return True
        except mysql.connector.Error as error:
            conexion.rollback();print("Guardar pedido:",error);return False

    @staticmethod
    def eliminar_pedido(id_pedido):
        if cursor is None: return False
        try:
            cursor.execute("DELETE FROM pedidos WHERE id_pedido=%s",(id_pedido,))
            if cursor.rowcount != 1: conexion.rollback();return False
            conexion.commit();return True
        except mysql.connector.Error as error:
            conexion.rollback();print("Eliminar pedido:",error);return False

    @staticmethod
    def guardar_usuario(usuario,clave,rol):
        if cursor is None: return False
        try:
            cifrada=bcrypt.hashpw(clave.encode('utf-8'),bcrypt.gensalt()).decode('utf-8')
            cursor.execute("SELECT id_usuario FROM usuarios ORDER BY id_usuario FOR UPDATE")
            candidato=1
            for (identificador,) in cursor.fetchall():
                if identificador != candidato: break
                candidato+=1
            cursor.execute("INSERT INTO usuarios(id_usuario,usuario,contrasena_hash,rol,activo) VALUES(%s,%s,%s,%s,1)",(candidato,usuario,cifrada,rol))
            conexion.commit();return True
        except mysql.connector.Error as error:
            conexion.rollback();print("Guardar usuario:",error);return False

    @staticmethod
    def cambiar_estado_usuario(id_usuario,activo):
        if cursor is None: return False
        try:
            cursor.execute("UPDATE usuarios SET activo=%s WHERE id_usuario=%s",(activo,id_usuario))
            if cursor.rowcount != 1: conexion.rollback();return False
            conexion.commit();return True
        except mysql.connector.Error as error:
            conexion.rollback();print("Cambiar estado usuario:",error);return False

    @staticmethod
    def eliminar_usuario(id_usuario):
        if cursor is None: return False
        try:
            cursor.execute("""DELETE FROM usuarios WHERE id_usuario=%s AND activo=0
                AND NOT EXISTS (SELECT 1 FROM productos p WHERE p.id_usuario_registro=usuarios.id_usuario OR p.id_usuario_modificacion=usuarios.id_usuario)
                AND NOT EXISTS (SELECT 1 FROM movimientos m WHERE m.id_usuario=usuarios.id_usuario)
                AND NOT EXISTS (SELECT 1 FROM pedidos p WHERE p.id_usuario=usuarios.id_usuario)""", (id_usuario,))
            eliminado=cursor.rowcount==1
            conexion.commit(); return eliminado
        except mysql.connector.Error as error:
            conexion.rollback(); print("Eliminar usuario:",error); return False
