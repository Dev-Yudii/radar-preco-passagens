# Radar de Preço de Passagens

## O que é o Radar de preço de Passagens?

Este projeto tem como objetivo analisar uma base de dados e cruzar os dados com os preços atuais de passagens aéreas, ajudando o usuário a identificar de forma fácil e rápida quais passagens estão apresentando um bom custo atualmente.

## Para quem é este projeto?

Este projeto foi feito para auxiliar agente/agências de viagens, se você procura constantemente por bons preços de passagens, e tem várias abas abertas, e não sabe se o preço atual da sua passagem está bom ou não, este projeto é pra você.

## Como é feita a classificação dos preços? 

Após a análise de diferentes variáveis, e descartadas algumas hipóteses, decidi usar quartis para determinar o quão bom é um preço. Variáveis como origem e destino acabam sendo imútaveis, pois o passageiro já definiu seu local de origem e destino, variáveis temporais não se aplicam nesse dataset com os dados que temos, pois temos um período curto com dados de setembro a dezembro (cerca de 3 meses) descartando sazonalidade, e em uma análise dividida em dias da semana os dados se mostraram constantes durante todos os dias análisados. Portanto em um dataset com poucas variáveis que causam a variação dos preços considerei que uma análise dos dados brutos estátisticos seria justo, sendo assim a divisão dos valores de acordo com seus quartis representa bem a distribuição de preços, e um valor entre 0-25% seria um ótimo valor, enquanto um valor de 25-50% seria considerado bom (abaixo da média) os demais valores seriam considerados na média ou acima, valendo a pena esperar para conseguir ofertas melhores. 