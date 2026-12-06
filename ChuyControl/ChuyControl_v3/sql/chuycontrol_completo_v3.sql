-- CHUYCONTROL V2 | MySQL / MariaDB 10.4 (XAMPP)
-- Actualizacion no destructiva de bd_chuycontrol (no elimina tablas existentes)
-- Para instalaciones nuevas o instalaciones previas con esquema original de usuarios/productos.
CREATE DATABASE IF NOT EXISTS bd_chuycontrol CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE bd_chuycontrol;

CREATE TABLE IF NOT EXISTS usuarios (
  id_usuario INT NOT NULL AUTO_INCREMENT,
  usuario VARCHAR(50) NOT NULL,
  contrasena_hash VARCHAR(255) NOT NULL,
  rol ENUM('administrador','empleado') NOT NULL,
  activo TINYINT(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (id_usuario),
  UNIQUE KEY uq_usuario (usuario)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS productos (
  id_producto INT NOT NULL AUTO_INCREMENT,
  nombre VARCHAR(100) NOT NULL,
  categoria VARCHAR(60) NOT NULL,
  precio_venta DECIMAL(10,2) NOT NULL,
  stock INT NOT NULL DEFAULT 0,
  stock_minimo INT NOT NULL DEFAULT 0,
  id_usuario_registro INT NOT NULL,
  PRIMARY KEY (id_producto),
  KEY idx_producto_usuario (id_usuario_registro),
  CONSTRAINT fk_producto_usuario FOREIGN KEY (id_usuario_registro) REFERENCES usuarios(id_usuario)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Las columnas extra se agregan solo si todavia no existen.
-- MariaDB 10.4 soporta ADD COLUMN IF NOT EXISTS.
ALTER TABLE usuarios
  ADD COLUMN IF NOT EXISTS nombres VARCHAR(100) NULL,
  ADD COLUMN IF NOT EXISTS apellidos VARCHAR(100) NULL,
  ADD COLUMN IF NOT EXISTS telefono VARCHAR(20) NULL,
  ADD COLUMN IF NOT EXISTS privilegios VARCHAR(255) NULL;

CREATE TABLE IF NOT EXISTS proveedores (
  id_proveedor INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(120) NOT NULL,
  telefono VARCHAR(20) NULL,
  correo VARCHAR(120) NULL,
  calle VARCHAR(100) NULL,
  numero VARCHAR(20) NULL,
  colonia VARCHAR(100) NULL,
  codigo_postal VARCHAR(10) NULL,
  activo TINYINT(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

ALTER TABLE productos
  ADD COLUMN IF NOT EXISTS descripcion VARCHAR(255) NULL,
  ADD COLUMN IF NOT EXISTS precio_costo DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  ADD COLUMN IF NOT EXISTS stock_maximo INT NOT NULL DEFAULT 999999,
  ADD COLUMN IF NOT EXISTS id_proveedor INT NULL,
  ADD COLUMN IF NOT EXISTS activo TINYINT(1) NOT NULL DEFAULT 1;

-- Se crean indices/relacion del proveedor solo si no existian, para permitir reejecutar el script.
SET @db_name = DATABASE();
SET @sql = IF((SELECT COUNT(*) FROM information_schema.statistics WHERE table_schema=@db_name AND table_name='productos' AND index_name='idx_producto_proveedor')=0,
  'ALTER TABLE productos ADD INDEX idx_producto_proveedor (id_proveedor)', 'SELECT 1');
PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;
SET @sql = IF((SELECT COUNT(*) FROM information_schema.table_constraints WHERE constraint_schema=@db_name AND table_name='productos' AND constraint_name='fk_producto_proveedor')=0,
  'ALTER TABLE productos ADD CONSTRAINT fk_producto_proveedor FOREIGN KEY (id_proveedor) REFERENCES proveedores(id_proveedor) ON DELETE SET NULL', 'SELECT 1');
PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;

CREATE TABLE IF NOT EXISTS movimientos (
  id_movimiento INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  id_producto INT NOT NULL,
  id_usuario INT NOT NULL,
  tipo ENUM('entrada','salida') NOT NULL,
  cantidad INT NOT NULL,
  fecha DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  motivo VARCHAR(200) NULL,
  stock_anterior INT NULL,
  stock_posterior INT NULL,
  CONSTRAINT fk_mov_producto FOREIGN KEY (id_producto) REFERENCES productos(id_producto),
  CONSTRAINT fk_mov_usuario FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario),
  KEY idx_mov_fecha (fecha)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS pedidos (
  id_pedido INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  id_proveedor INT NOT NULL,
  id_usuario INT NOT NULL,
  fecha_pedido DATE NOT NULL,
  fecha_entrega_estimada DATE NULL,
  fecha_entrega_real DATE NULL,
  dias_retraso INT NOT NULL DEFAULT 0,
  estado ENUM('creado','en_proceso','enviado','retrasado','entregado','cancelado') NOT NULL DEFAULT 'creado',
  observaciones VARCHAR(255) NULL,
  CONSTRAINT fk_pedido_proveedor FOREIGN KEY (id_proveedor) REFERENCES proveedores(id_proveedor),
  CONSTRAINT fk_pedido_usuario FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS detalle_pedido (
  id_detalle_pedido INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  id_pedido INT NOT NULL,
  id_producto INT NOT NULL,
  cantidad INT NOT NULL,
  precio_unitario DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  UNIQUE KEY uq_pedido_producto (id_pedido, id_producto),
  CONSTRAINT fk_det_pedido FOREIGN KEY (id_pedido) REFERENCES pedidos(id_pedido) ON DELETE CASCADE,
  CONSTRAINT fk_det_producto FOREIGN KEY (id_producto) REFERENCES productos(id_producto)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Comprobacion de tablas
SHOW TABLES;


-- Ampliación para los mockups del formulario Productos y auditoría sencilla.
ALTER TABLE productos
  ADD COLUMN IF NOT EXISTS codigo VARCHAR(40) NULL,
  ADD COLUMN IF NOT EXISTS id_usuario_modificacion INT NULL,
  ADD COLUMN IF NOT EXISTS fecha_modificacion DATETIME NULL;
-- Si hay productos antiguos sin código, se les asigna uno identificable.
UPDATE productos SET codigo=CONCAT('PRD-',LPAD(id_producto,5,'0')) WHERE codigo IS NULL OR codigo='';
-- ÍNDICE UNIQUE se crea solo si aún no existe para permitir reimportar.
SET @sql=IF((SELECT COUNT(*) FROM information_schema.statistics WHERE table_schema=DATABASE() AND table_name='productos' AND index_name='uq_productos_codigo')=0,
'ALTER TABLE productos ADD UNIQUE KEY uq_productos_codigo(codigo)', 'SELECT 1');
PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;
SET @sql=IF((SELECT COUNT(*) FROM information_schema.table_constraints WHERE constraint_schema=DATABASE() AND table_name='productos' AND constraint_name='fk_productos_modificador')=0,
'ALTER TABLE productos ADD CONSTRAINT fk_productos_modificador FOREIGN KEY(id_usuario_modificacion) REFERENCES usuarios(id_usuario) ON DELETE SET NULL', 'SELECT 1');
PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;
-- Descripción, costos y proveedor ya están creados en la parte inicial.
-- Se conserva la relación del pedido con sus artículos a través de detalle_pedido.
