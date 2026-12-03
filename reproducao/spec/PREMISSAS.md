# PREMISSAS (gerado por `ferramentas/calc.py` — não editar à mão)

Toda premissa aparece no texto do relatório como premissa, com esta numeração. Comparadores externos: `caso/dados/benchmarks_calculos.csv`.

| ID | Premissa | Valor | Fonte / justificativa |
|---|---|---|---|
| P01 | Capacidade da linha-caso | 375 hL/h | 3.000 hL por turno de 8 h (Gois e Ribeiro, 2022, p. 18–19). Aplicada à Linha 101 por ser a linha de retornáveis da mesma planta (correspondência L501 ↔ L101 provável, não afirmada). |
| P02 | Margem de contribuição por hL | R$ 199,70/hL | Receita líquida (R$ 381,3/hL) menos custo do produto sem D&A (R$ 181,6/hL), Ambev Cerveja Brasil 2022 (20-F). Ano de 2022 para casar com o orçamento da linha. |
| P03 | Valoração da hora parada | 25% da margem teórica (sensibilidade 10% / 25% / 100%) | A margem teórica supõe que toda a produção perdida seria vendida; parte é recuperada em outras linhas ou em horas extras. 25% é conservador e a sensibilidade mostra os extremos. |
| P04 | Orçamento atual da linha | R$ 1.278.830/ano | Gasto real jan–jul/2022 da L501 (R$ 745.984) anualizado. Assumido como materiais + serviços, sem mão de obra própria: o valor equivale a 0,2–0,3% da receita estimada, muito abaixo da ABRAMAN (1,40% a 4%). |
| P05 | Quadro atual de manutenção da linha | 6 técnicos + 1 supervisor | Seis técnicos abriram notas na L101 (Medeiros, 2025, Tab. 4, piso) e o papel de supervisor de manutenção da linha é citado (p. 49–65). |
| P06 | Custo mensal de um técnico próprio | salário CAGED × (1 + 73,83%) | Salário médio do técnico (R$ 3.677,85, Novo CAGED) com encargos de mensalista do SINAPI-MG (73,83%). Supervisor = 1,5 × técnico. |
| P07 | Parcela corretiva do gasto atual | 30,86% | Distribuição ABRAMAN 2013 (base Hh) usada como proxy: a fonte do caso não separa o gasto por tipo. |
| P08 | Meta de redução das falhas da ECX/DCX | −40% em 12 meses | A DCX caiu 42% (4.627 → 2.660 falhas/mês) em seis meses no programa de manutenção autônoma da mesma planta (Medeiros, 2025, p. 68). |
| P09 | Ganho de eficiência da linha (OAE) | +3,0 p.p. | ECX + DCX = 38% das falhas da linha (set/24). −40% nelas = −15% nas falhas da linha. Medeiros obteve +6,8 p.p. com −11,5% das falhas; adotamos menos da metade, por prudência. |
| P10 | Horas de operação por ano | 8.396 h | 8.760 h − 52 paradas semanais × 7 h. |
| P11 | Restauração inicial da ECX/DCX (investimento único) | R$ 120.000 | Kits de tulipas, placas-guia, correias, rolamentos e sensores; ≈ 1,1 mês do gasto da linha. Sem cotação: valor de ordem de grandeza. |
| P12 | Preditiva ampliada (sensores nos motorredutores) | R$ 45.760/ano | Contrato de sensores de R$ 228.800 por 5 anos para uma linha de cervejaria (Silva, 2023). |
| P13 | Novo cargo | 1 técnico de planejamento e confiabilidade (PCM) da linha | Faltava programação definida para o dia de PCM e o LLR do operador era esquecido (CIL, na fonte; Medeiros, 2025, p. 55); a aderência chegou a 67,69% (Gois e Ribeiro, 2022). |
| P14 | Treinamento dos operadores | 16 operadores × 26 h; R$ 997 por pessoa/ano; hora do operador com encargos | 26 h/ano é a média do público operacional da Ambev em 2022; R$ 997 é o investimento médio da indústria (ABTD). A hora do operador vale o salário médio do operador de máquina de envasar líquidos (R$ 2.318,53, CBO 7841-20, Novo CAGED) com os encargos de mensalista do SINAPI-MG (73,83%), sobre 220 h pagas. |
| P15 | Redução do gasto corretivo no regime | −30% da parcela corretiva a partir do ano 2 | Coerente com a meta de −40% nas falhas da ECX/DCX, aplicada com desconto sobre toda a linha. |
| P16 | Horas produtivas de um técnico | 187 h/mês | 220 h pagas × 85% de tempo produtivo (deslocamentos, reuniões, treinamentos). |
| P17 | Preço-hora do terceiro | fator K 2,38 × salário-hora do técnico | Método TCU de formação de preço de serviço (encargos de MG), nota 06. |
| P18 | Satisfação da empresa com a manutenção da ECX/DCX | baixa (2 de 5), inferida | Nenhuma fonte mede satisfação. Inferida de proxies documentados: orçamento +35,7% em jan/22, aderência de 67,69%, ECX com 45–48% de disponibilidade. Propõe-se questionário (Apêndice). |
