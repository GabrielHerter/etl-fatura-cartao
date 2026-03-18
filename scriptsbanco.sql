CREATE TABLE dim_titular (
    nome_no_cartao VARCHAR(100),
    final_do_cartao INT,
    id_titular SERIAL PRIMARY KEY
);

CREATE TABLE dim_categoria (
    nome_categoria VARCHAR(150),
    id_categoria SERIAL PRIMARY KEY
);

CREATE TABLE dim_estabelecimento (
    nome_estabelecimento VARCHAR(255),
    id_estabelecimento SERIAL PRIMARY KEY
);

CREATE TABLE dim_data (
    id_data SERIAL PRIMARY KEY,
    data_completa DATE,
    dia INT,
    mes INT,
    ano INT,
    trimestre INT
);

CREATE TABLE fato_transacao (
    id_data INT REFERENCES dim_data(id_data),
    id_titular INT REFERENCES dim_titular(id_titular),
    id_categoria INT REFERENCES dim_categoria(id_categoria),
    id_estabelecimento INT REFERENCES dim_estabelecimento(id_estabelecimento),
    valor_brl DECIMAL(10,2),
    valor_usd DECIMAL(10,2),
    cotacao DECIMAL(10,2),
    num_parcela INT,
    total_parcelas INT
);

-- Comandos COPY para criacao de dados limpos
COPY dim_titular FROM 'C:/seu/caminho/dados_limpos/dim_titular.csv' DELIMITER ',' CSV HEADER;
COPY dim_categoria FROM 'C:/seu/caminho/dados_limpos/dim_categoria.csv' DELIMITER ',' CSV HEADER;
COPY dim_estabelecimento FROM 'C:/seu/caminho/dados_limpos/dim_estabelecimento.csv' DELIMITER ',' CSV HEADER;
COPY dim_data FROM 'C:/seu/caminho/dados_limpos/dim_data.csv' DELIMITER ',' CSV HEADER;
COPY fato_transacao FROM 'C:/seu/caminho/dados_limpos/fato_transacao.csv' DELIMITER ',' CSV HEADER;