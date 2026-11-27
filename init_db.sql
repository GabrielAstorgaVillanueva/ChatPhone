-- Esquema inicial de tablas para interacciones y derivaciones

CREATE TABLE IF NOT EXISTS interacciones (
    id VARCHAR(64) PRIMARY KEY,
    cliente_id VARCHAR(32) NOT NULL,
    canal VARCHAR(16) NOT NULL,
    mensaje_original TEXT NOT NULL,
    mensaje_anonimizado TEXT NOT NULL,
    ruta_tomada VARCHAR(32) NOT NULL,
    respuesta TEXT NOT NULL,
    latencia_ms INT NOT NULL,
    feedback_score INT DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS derivaciones (
    id SERIAL PRIMARY KEY,
    interaction_id VARCHAR(64) REFERENCES interacciones(id),
    cliente_id VARCHAR(32) NOT NULL,
    motivo VARCHAR(64) NOT NULL,
    prioridad VARCHAR(16) DEFAULT 'ALTA',
    estado VARCHAR(16) DEFAULT 'PENDIENTE',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Índices útiles
CREATE INDEX IF NOT EXISTS idx_interacciones_cliente ON interacciones(cliente_id);
CREATE INDEX IF NOT EXISTS idx_interacciones_ruta ON interacciones(ruta_tomada);
CREATE INDEX IF NOT EXISTS idx_interacciones_created ON interacciones(created_at);
CREATE INDEX IF NOT EXISTS idx_derivaciones_estado ON derivaciones(estado);
CREATE INDEX IF NOT EXISTS idx_derivaciones_created ON derivaciones(created_at);
