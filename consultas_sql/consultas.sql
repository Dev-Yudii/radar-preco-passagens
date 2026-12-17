-- 1. Menor preço por rota
SELECT r.descricao AS rota, MIN(p.preco) AS preco_minimo
FROM rotas r
JOIN voos v ON r.rota_id = v.rota_id
JOIN precos p ON v.voo_id = p.voo_id
GROUP BY r.rota_id;

-- 2. Preço médio por rota
SELECT r.descricao AS rota, ROUND(AVG(p.preco), 2) AS preco_medio
FROM rotas r
JOIN voos v ON r.rota_id = v.rota_id
JOIN precos p ON v.voo_id = p.voo_id
GROUP BY r.rota_id;

-- 3. Tendência: compara preço mais recente com a média histórica
SELECT r.descricao AS rota,
    ROUND(AVG(p.preco), 2) AS media_historica,
    (SELECT p2.preco 
     FROM precos p2 
     JOIN voos v2 ON p2.voo_id = v2.voo_id 
     WHERE v2.rota_id = r.rota_id 
     ORDER BY p2.data_coleta DESC 
     LIMIT 1) AS preco_recente,
    CASE 
        WHEN (SELECT p2.preco 
              FROM precos p2 
              JOIN voos v2 ON p2.voo_id = v2.voo_id 
              WHERE v2.rota_id = r.rota_id 
              ORDER BY p2.data_coleta DESC 
              LIMIT 1) > AVG(p.preco) * 1.05 THEN 'ALTA'
        WHEN (SELECT p2.preco 
              FROM precos p2 
              JOIN voos v2 ON p2.voo_id = v2.voo_id 
              WHERE v2.rota_id = r.rota_id 
              ORDER BY p2.data_coleta DESC 
              LIMIT 1) < AVG(p.preco) * 0.95 THEN 'QUEDA'
        ELSE 'ESTAVEL'
    END AS tendencia
FROM rotas r
JOIN voos v ON r.rota_id = v.rota_id
JOIN precos p ON v.voo_id = p.voo_id
GROUP BY r.rota_id;

-- 4. Classificação de preços
SELECT r.descricao AS rota,
    p.preco,
    ROUND(p.media_rota, 2) AS media,
    CASE 
        WHEN p.preco < p.percentil25_rota THEN 'Ótimo Preço'
        WHEN p.preco < p.percentil50_rota THEN 'Bom preço'
        ELSE 'Preço acima da média'
    END AS classificacao
FROM precos p
JOIN voos v ON p.voo_id = v.voo_id
JOIN rotas r ON v.rota_id = r.rota_id
WHERE r.origem = 'GRU' AND r.destino = 'GIG'
ORDER BY p.preco ASC;

