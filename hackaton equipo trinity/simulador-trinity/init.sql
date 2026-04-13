-- Script de inicialización de base de datos
-- Se ejecuta automáticamente cuando se crea el contenedor por primera vez

USE simulador_trinity;

-- Tabla de usuarios
CREATE TABLE IF NOT EXISTS usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    nombre VARCHAR(255) NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Tabla de perfiles de inversión
CREATE TABLE IF NOT EXISTS perfiles_inversion (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT,
    rentabilidad_esperada DECIMAL(5,2),
    volatilidad DECIMAL(5,2),
    porcentaje_renta_variable DECIMAL(5,2),
    porcentaje_renta_fija DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uk_nombre (nombre)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Tabla de simulaciones
CREATE TABLE IF NOT EXISTS simulaciones (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario_id INT NOT NULL,
    perfil_id INT NOT NULL,
    edad INT NOT NULL,
    horizonte INT NOT NULL,
    tipo_aporte ENUM('mensual', 'unico') NOT NULL,
    monto_aporte DECIMAL(15,2) NOT NULL,
    incremento_anual_aporte DECIMAL(5,2) DEFAULT 0,
    capital_proyectado DECIMAL(15,2),
    total_aportado DECIMAL(15,2),
    rendimiento_estimado DECIMAL(15,2),
    version_modelo VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
    FOREIGN KEY (perfil_id) REFERENCES perfiles_inversion(id),
    INDEX idx_usuario (usuario_id),
    INDEX idx_fecha (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Tabla de proyecciones anuales (detalle de cada simulación)
CREATE TABLE IF NOT EXISTS proyecciones_anuales (
    id INT AUTO_INCREMENT PRIMARY KEY,
    simulacion_id INT NOT NULL,
    anio INT NOT NULL,
    edad INT NOT NULL,
    aporte_anual DECIMAL(15,2) NOT NULL,
    saldo_estimado DECIMAL(15,2) NOT NULL,
    FOREIGN KEY (simulacion_id) REFERENCES simulaciones(id) ON DELETE CASCADE,
    INDEX idx_simulacion (simulacion_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Tabla de alertas
CREATE TABLE IF NOT EXISTS alertas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario_id INT NOT NULL,
    tipo VARCHAR(100) NOT NULL,
    mensaje TEXT NOT NULL,
    severidad ENUM('info', 'warning', 'error') DEFAULT 'info',
    leida BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
    INDEX idx_usuario_leida (usuario_id, leida)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Insertar perfiles de inversión por defecto
INSERT INTO perfiles_inversion (nombre, descripcion, rentabilidad_esperada, volatilidad, porcentaje_renta_variable, porcentaje_renta_fija)
VALUES 
    ('Conservador', 'Perfil de bajo riesgo, enfocado en preservar el capital', 4.50, 5.00, 20.00, 80.00),
    ('Moderado', 'Perfil balanceado entre riesgo y rentabilidad', 6.50, 10.00, 50.00, 50.00),
    ('Agresivo', 'Perfil de alto riesgo, buscando maximizar rentabilidad', 9.00, 18.00, 80.00, 20.00)
ON DUPLICATE KEY UPDATE nombre=nombre;

-- Usuario de prueba (contraseña: test123)
-- Hash bcrypt de 'test123'
INSERT INTO usuarios (email, nombre, hashed_password, is_active)
VALUES ('test@trinity.com', 'Usuario de Prueba', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5lW4cXxu4L3oK', TRUE)
ON DUPLICATE KEY UPDATE email=email;
