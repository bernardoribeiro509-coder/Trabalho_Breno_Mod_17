

-- 1. ponto de recolha

CREATE TABLE IF NOT EXISTS pontos_recolha(
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    localizacao VARCHAR(255) NOT NULL,
    contacto VARCHAR(50),
    email VARCHAR(150),
    latitude DECIMAL(9,6),
    longitude DECIMAL(9,6)
);

-- coordenadas do ponto no mapa (para bases de dados criadas antes destas colunas)
ALTER TABLE pontos_recolha ADD COLUMN IF NOT EXISTS latitude DECIMAL(9,6);
ALTER TABLE pontos_recolha ADD COLUMN IF NOT EXISTS longitude DECIMAL(9,6);

-- 2. tipos de vidro

CREATE TABLE IF NOT EXISTS tipos_vidro(
    id INT AUTO_INCREMENT PRIMARY KEY,
    cor VARCHAR(50) NOT NULL,
    qualidade VARCHAR(50) NOT NULL,
    descricao text
);

-- 3. lotes de vidro

CREATE TABLE IF NOT EXISTS lotes_vidro(
    id INT AUTO_INCREMENT PRIMARY KEY,
    tipos_vidro_id INT NOT NULL,
    pontos_recolha_id iNT NOT NULL,
    peso_kg DECIMAL (10,3) NOT NULL,
    data_recolha DATE NOT NULL,
    estado VARCHAR(20) NOT NULL DEFAULT 'disponivel',

    CONSTRAINT fk_lote_tipo
        FOREIGN KEY (tipos_vidro_id)
        REFERENCES tipos_vidro(id),

    CONSTRAINT fk_lote_ponto
        FOREIGN  KEY (pontos_recolha_id)
        REFERENCES pontos_recolha(id),

    CONSTRAINT chk_peso_lote
        CHECK (peso_kg > 0),

    CONSTRAINT chl_estado_lote
        CHECK (estado IN ('disponivel', 'reservado', 'vendido'))
);

-- 4. CLIENTES

CREATE TABLE IF NOT EXISTS clientes(
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    empresa VARCHAR(150),
    nif VARCHAR(10) UNIQUE,
    email VARCHAR(150),
    telefone VARCHAR(50)
);

-- 5, ENCOMENDAS

CREATE TABLE IF NOT EXISTS encomendas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    cliente_id INT NOT NULL,
    data_ecomenda DATE NOT NULL,
    valor_total DECIMAL(12,2) NOT NULL DEFAULT 0,
    estado VARCHAR(20) NOT NULL DEFAULT 'pendente',

    CONSTRAINT fk_encomenda_cliente
        FOREIGN KEY (cliente_id)
        REFERENCES clientes(id),

    CONSTRAINT chk_valor_encomenda
        CHECK (valor_total >= 0),

    CONSTRAINT chk_estado_encomenda
        CHECK (estado IN(
            'pendente',
            'confirmada',
            'faturada',
            'cancelada'
        ))
);

-- 6. ITENS DAS ENCOMENDAS

CREATE TABLE IF NOT EXISTS itens_encomenda (
    id INT AUTO_INCREMENT PRIMARY KEY,
    encomenda_id INT NOT NULL,
    lote_id INT NOT NULL,
    tipos_vidro_id INT NOT NULL,
    peso DECIMAL(10,3) NOT NULL,
    preco_unitario DECIMAL(10,2) NOT NULL,
    total_linha DECIMAL(12,2) NOT NULL,

    CONSTRAINT fk_item_encomenda
        FOREIGN KEY (encomenda_id)
        REFERENCES encomendas(id),

    CONSTRAINT fk_item_lote
        FOREIGN KEY (lote_id)
        REFERENCES lotes_vidro(id),

    CONSTRAINT fk_item_tipo
        FOREIGN KEY (tipos_vidro_id)
        REFERENCES tipos_vidro(id),

    CONSTRAINT chk_peso_item
        CHECK (peso > 0),

    CONSTRAINT chk_preco_item
        CHECK (preco_unitario >=0),
    
    CONSTRAINT chk_total_linha
        CHECK (total_linha >= 0)
);

-- 7. FATURAS

CREATE TABLE IF NOT EXISTS faturas(
    id iNT AUTO_INCREMENT PRIMARY KEY,
    encomenda_id INT NOT NULL UNIQUE,
    data_fatura DATE NOT NULL,
    valor DECIMAL (12,2) NOT NULL,
    data_pagamento DATE,

    CONSTRAINT fk_fatura_encomenda
        FOREIGN KEy (encomenda_id)
        REFERENCES encomendas(id),

    CONSTRAINT chk_valor_fatura
        CHECK (valor >= 0)
);

-- 8. UTILIZADORES

CREATE TABLE IF NOT EXISTS utilizadores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'operador',

    CONSTRAINT chk_role_utilizador
        CHECK (role IN ('cliente', 'operador'))
);

-- 9. DEPÓSITOS DE VIDRO (feitos pelos clientes nos pontos de recolha)

CREATE TABLE IF NOT EXISTS depositos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    utilizador_id INT NOT NULL,
    pontos_recolha_id INT NOT NULL,
    tipos_vidro_id INT NOT NULL,
    peso_kg DECIMAL(10,3) NOT NULL,
    data_deposito DATE NOT NULL,
    estado VARCHAR(20) NOT NULL DEFAULT 'pendente',
    lote_id INT,

    CONSTRAINT fk_deposito_utilizador
        FOREIGN KEY (utilizador_id)
        REFERENCES utilizadores(id),

    CONSTRAINT fk_deposito_ponto
        FOREIGN KEY (pontos_recolha_id)
        REFERENCES pontos_recolha(id),

    CONSTRAINT fk_deposito_tipo
        FOREIGN KEY (tipos_vidro_id)
        REFERENCES tipos_vidro(id),

    CONSTRAINT fk_deposito_lote
        FOREIGN KEY (lote_id)
        REFERENCES lotes_vidro(id),

    CONSTRAINT chk_peso_deposito
        CHECK (peso_kg > 0),

    CONSTRAINT chk_estado_deposito
        CHECK (estado IN ('pendente', 'aceite', 'rejeitado'))
);