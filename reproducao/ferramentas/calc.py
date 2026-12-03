"""Fonte única dos números do trabalho (relatório e apresentação).

Uso (na raiz do projeto): python -X utf8 -E -P ferramentas/calc.py
Saídas:
  analise/numeros.json        todos os resultados (lidos pelo relatório e pelos slides)
  analise/tabelas/*.csv       tabelas (separador ";", UTF-8 com BOM)
  analise/graficos/*.png      gráficos na paleta ESEG
  spec/PREMISSAS.md           premissas com valor, fonte e justificativa (gerado — não editar à mão)

Convenção: DADOS = números documentados (fonte e página); PREMISSAS = estimativas declaradas;
BENCH = comparadores externos. Todo resultado derivado sai de funções abaixo.
"""
import csv
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "analise")
TAB = os.path.join(OUT, "tabelas")
GRA = os.path.join(OUT, "graficos")
for d in (OUT, TAB, GRA):
    os.makedirs(d, exist_ok=True)

# Paleta ESEG (Eseg/design-system/tokens.json)
MARINHO, TURQ, AMBAR, CINZA, CINZA2, ERRO, VERDE = "#08223D", "#00A1B8", "#F1B634", "#C2C3C7", "#999BA1", "#F04438", "#12B76A"
plt.rcParams.update({"font.family": "Arial", "font.size": 11, "axes.edgecolor": CINZA2,
                     "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 100})

G = "Gois e Ribeiro (2022)"
M = "Medeiros (2025)"

# ---------------------------------------------------------------- DADOS (documentados)
DADOS = {
    "capacidade_hl_turno": (3000, "hL por turno de 8 h (L501, retornável 1 L)", G, "p. 18–19"),
    "planos_sap": (586, "planos de manutenção no SAP (L501): 414 < 12 meses, 172 ≥ 12 meses", G, "p. 22"),
    "os_corretivas": ({2018: 612, 2019: 678, 2020: 1047, 2021: 996}, "OS corretivas por ano (L501)", G, "p. 23"),
    "mpa_jan22": (67.69, "% de execução do plano (294 previstas, 199 feitas, 95 pendentes), jan/22", G, "p. 26"),
    "mpa_jul22": (98.4, "% de execução do plano, jul/22", G, "p. 32"),
    "orc_l501": ({"jan": (73485, 99723), "fev": (119806, 111542), "mar": (121745, 114553), "abr": (77233, 82964),
                  "mai": (115843, 112731), "jun": (105846, 99875), "jul": (126987, 124596)},
                 "orçamento de manutenção L501 (planejado, real) em R$, 2022", G, "p. 27, 33"),
    "dm_set24": ({"DPL1": 61.38, "DCX": 55.06, "LGF": 80.91, "UIP": 92.41, "ECH": 79.53, "PZ": 99.70,
                  "ROT1": 75.28, "ROT2": 75.95, "ECX": 48.09, "PL1": 50.65}, "disponibilidade de máquina (%) set/24", M, "p. 51"),
    "dm_out24": ({"DPL1": 61.23, "DCX": 49.55, "LGF": 82.69, "UIP": 91.68, "ECH": 73.89, "PZ": 99.61,
                  "ROT1": 69.27, "ROT2": 74.45, "ECX": 45.07, "PL1": 53.59}, "disponibilidade de máquina (%) out/24", M, "p. 53"),
    "falhas_set24": ({"PL1": 5961, "ECX": 5759, "DCX": 4527, "DPL1": 2776, "ECH": 2066, "LGF": 1355, "UIP": 1345,
                      "ROT1": 1256, "ROT2": 1130, "PZ": 9, "Transportes": 552 + 110 + 62, "PL2": 60},
                     "falhas micro + macro por mês, set/24 (total 26.968)", M, "p. 51"),
    "falhas_out24": ({"PL1": 5734, "ECX": 5044, "DCX": 4492, "DPL1": 2792, "ECH": 2361, "LGF": 1394, "UIP": 1094,
                      "ROT1": 1227, "ROT2": 1115, "PZ": 21, "Transportes": 464 + 165 + 62, "PL2": 65},
                     "falhas micro + macro por mês, out/24 (total 26.030)", M, "p. 52"),
    "falhas_macro_ecx": ({"set/24": 178, "out/24": 203}, "falhas macro da ECX por mês", M, "p. 51–52"),
    "falhas_macro_dcx": ({"set/24": 127, "out/24": 170}, "falhas macro da DCX por mês", M, "p. 51–52"),
    "status_ecx": ({"set/24": {"produzindo": 33, "falha": 36, "falta": 20, "acúmulo": 12},
                    "out/24": {"produzindo": 31, "falha": 38, "falta": 17, "acúmulo": 14}}, "% do tempo da ECX por status", M, "p. 52–53"),
    "linha_antes_depois": ({"OAE (%)": (39.06, 45.86), "Disponibilidade (%)": (86.58, 87.67), "MTBF (h)": (1.46, 1.63),
                            "MTTR (min)": (23.79, 26.36), "Execução CIL (%)": (88.37, 98.65)},
                           "indicadores da Linha 101 antes → depois do programa de MA", M, "p. 54, 68–69"),
    "dcx_falhas_antes_depois": ((4627, 2660), "falhas/mês da DCX, set/24 → mar/25", M, "p. 68"),
    "operadores_linha": (16, "operadores que abriram notas na L101 (piso do quadro)", M, "p. 66, Tab. 4"),
    "tecnicos_linha": (6, "técnicos que abriram notas na L101 (piso do quadro)", M, "p. 66, Tab. 4"),
    "janela_parada": ("23:00–06:00", "janela da parada semanal (PCM), terça, lido de figura", M, "p. 63, Tab. 3"),
}

# Parada semanal: cortes de produção e atividades (Medeiros 2025, p. 63, lido de figura)
CORTES = {"DPL": "23:00", "DCX": "23:30", "LGF": "00:45", "ECH": "01:45", "ROT1": "03:00", "ROT2": "03:00", "ECX": "03:30", "PL": "04:00"}

# ---------------------------------------------------------------- COMPARADORES
BENCH = {
    "rol_hl": ({2022: 381.3, 2023: 418.7, 2024: 429.5, 2025: 450.0}, "receita líquida por hL, Cerveja Brasil (R$)", "Ambev, 20-F e releases 4T22–4T25"),
    "custo_hl_2022": (181.6, "custo do produto vendido sem D&A por hL, Cerveja Brasil 2022 (R$)", "Ambev, 20-F 2022"),
    "abraman_2011_ab": (1.40, "custo de manutenção / faturamento, Alimento e Bebida (%)", "ABRAMAN 2011 apud Gonçalves Junior et al. (2015)"),
    "abraman_2017_setor": (4.0, "custo de manutenção / faturamento, Açúcar e Álcool, Alimentos e Bebidas (%)", "ABRAMAN 2017 apud Sandim (2021)"),
    "abraman_brasil": (4.13, "custo de manutenção / faturamento, média Brasil 1995/2007 (%)", "ABRAMAN apud Kardec e Nascif (2009) [A08 p22]"),
    "wireman": ((2.0, 5.0), "faixa de custo de manutenção / faturamento (%)", "Wireman (2004) [A08 p23]"),
    "abraman_2017_comp": ((40, 40, 20), "composição do custo: pessoal / material / terceiros (%)", "ABRAMAN 2017 apud Sandim (2021)"),
    "abraman_2017_disp": ((81, 87), "disponibilidade: setor / média geral (%)", "ABRAMAN 2017 apud Sandim (2021)"),
    "abraman_2013_tipos": ((30.86, 36.55, 18.82, 13.77), "distribuição corretiva / preventiva / preditiva / outros (% Hh)", "ABRAMAN 2013 apud Xavier (2015)"),
    "oee_classe_mundial": (85.0, "OEE classe mundial (%)", "Hansen (2006 apud Nascimento, 2019)"),
    "oee_santos": (43.32, "OEE de linha de cerveja retornável (372 hL/h) (%)", "Santos (2008)"),
    "cintra_mtbf": ((4.88, 9.98), "MTBF antes → depois, linha de refrigerante PET (h)", "Cintra (2023)"),
    "cintra_mttr": ((26.82, 15.72), "MTTR antes → depois, linha de refrigerante PET (min)", "Cintra (2023)"),
    "sal_tecnico": (3677.85, "salário médio, técnico de manutenção industrial CBO 3131-20 (R$/mês)", "Portal Salário / Novo CAGED (2026)"),
    "sal_mecanico": (3169.62, "salário médio, mecânico de manutenção CBO 9113-05 (R$/mês)", "Portal Salário / Novo CAGED (2026)"),
    "sal_operador": (2318.53, "salário médio, operador de máquina de envasar líquidos CBO 7841-20 (R$/mês)", "Portal Salário / Novo CAGED (atualizado em 03/12/2026)"),
    "sal_eletricista": (3088.60, "salário médio, eletricista de manutenção CBO 9511-05 (R$/mês)", "Portal Salário / Novo CAGED (2026)"),
    "encargos_mensalista": (73.83, "encargos sociais sobre salário, mensalista, MG, sem desoneração (%)", "CAIXA, SINAPI, Apêndice 13 (2026)"),
    "fator_k": (2.38, "fator K de preço de serviço terceirizado (encargos MG)", "método TCU, adaptado (nota 06)"),
    "preditiva_sensores": (228800, "contrato de sensores de preditiva por 5 anos, uma linha (R$)", "Silva (2023)"),
    "trein_ambev_h": (26, "horas de treinamento/ano, público operacional (h)", "Ambev, Relatório ESG 2022 (GRI 404-1)"),
    "trein_abtd_rs": (997, "investimento em treinamento por colaborador/ano, indústria (R$)", "ABTD, Panorama 2020/21"),
}

# ---------------------------------------------------------------- PREMISSAS (declaradas)
PREMISSAS = [
    ("P01", "Capacidade da linha-caso", "375 hL/h", "3.000 hL por turno de 8 h (Gois e Ribeiro, 2022, p. 18–19). Aplicada à Linha 101 por ser a linha de retornáveis da mesma planta (correspondência L501 ↔ L101 provável, não afirmada)."),
    ("P02", "Margem de contribuição por hL", "R$ 199,70/hL", "Receita líquida (R$ 381,3/hL) menos custo do produto sem D&A (R$ 181,6/hL), Ambev Cerveja Brasil 2022 (20-F). Ano de 2022 para casar com o orçamento da linha."),
    ("P03", "Valoração da hora parada", "25% da margem teórica (sensibilidade 10% / 25% / 100%)", "A margem teórica supõe que toda a produção perdida seria vendida; parte é recuperada em outras linhas ou em horas extras. 25% é conservador e a sensibilidade mostra os extremos."),
    ("P04", "Orçamento atual da linha", "R$ 1.278.830/ano", "Gasto real jan–jul/2022 da L501 (R$ 745.984) anualizado. Assumido como materiais + serviços, sem mão de obra própria: o valor equivale a 0,2–0,3% da receita estimada, muito abaixo da ABRAMAN (1,40% a 4%)."),
    ("P05", "Quadro atual de manutenção da linha", "6 técnicos + 1 supervisor", "Seis técnicos abriram notas na L101 (Medeiros, 2025, Tab. 4, piso) e o papel de supervisor de manutenção da linha é citado (p. 49–65)."),
    ("P06", "Custo mensal de um técnico próprio", "salário CAGED × (1 + 73,83%)", "Salário médio do técnico (R$ 3.677,85, Novo CAGED) com encargos de mensalista do SINAPI-MG (73,83%). Supervisor = 1,5 × técnico."),
    ("P07", "Parcela corretiva do gasto atual", "30,86%", "Distribuição ABRAMAN 2013 (base Hh) usada como proxy: a fonte do caso não separa o gasto por tipo."),
    ("P08", "Meta de redução das falhas da ECX/DCX", "−40% em 12 meses", "A DCX caiu 42% (4.627 → 2.660 falhas/mês) em seis meses no programa de manutenção autônoma da mesma planta (Medeiros, 2025, p. 68)."),
    ("P09", "Ganho de eficiência da linha (OAE)", "+3,0 p.p.", "ECX + DCX = 38% das falhas da linha (set/24). −40% nelas = −15% nas falhas da linha. Medeiros obteve +6,8 p.p. com −11,5% das falhas; adotamos menos da metade, por prudência."),
    ("P10", "Horas de operação por ano", "8.396 h", "8.760 h − 52 paradas semanais × 7 h."),
    ("P11", "Restauração inicial da ECX/DCX (investimento único)", "R$ 120.000", "Kits de tulipas, placas-guia, correias, rolamentos e sensores; ≈ 1,1 mês do gasto da linha. Sem cotação: valor de ordem de grandeza."),
    ("P12", "Preditiva ampliada (sensores nos motorredutores)", "R$ 45.760/ano", "Contrato de sensores de R$ 228.800 por 5 anos para uma linha de cervejaria (Silva, 2023)."),
    ("P13", "Novo cargo", "1 técnico de planejamento e confiabilidade (PCM) da linha", "Faltava programação definida para o dia de PCM e o LLR do operador era esquecido (CIL, na fonte; Medeiros, 2025, p. 55); a aderência chegou a 67,69% (Gois e Ribeiro, 2022)."),
    ("P14", "Treinamento dos operadores", "16 operadores × 26 h; R$ 997 por pessoa/ano; hora do operador com encargos", "26 h/ano é a média do público operacional da Ambev em 2022; R$ 997 é o investimento médio da indústria (ABTD). A hora do operador vale o salário médio do operador de máquina de envasar líquidos (R$ 2.318,53, CBO 7841-20, Novo CAGED) com os encargos de mensalista do SINAPI-MG (73,83%), sobre 220 h pagas."),
    ("P15", "Redução do gasto corretivo no regime", "−30% da parcela corretiva a partir do ano 2", "Coerente com a meta de −40% nas falhas da ECX/DCX, aplicada com desconto sobre toda a linha."),
    ("P16", "Horas produtivas de um técnico", "187 h/mês", "220 h pagas × 85% de tempo produtivo (deslocamentos, reuniões, treinamentos)."),
    ("P17", "Preço-hora do terceiro", "fator K 2,38 × salário-hora do técnico", "Método TCU de formação de preço de serviço (encargos de MG), nota 06."),
    ("P18", "Satisfação da empresa com a manutenção da ECX/DCX", "baixa (2 de 5), inferida", "Nenhuma fonte mede satisfação. Inferida de proxies documentados: orçamento +35,7% em jan/22, aderência de 67,69%, ECX com 45–48% de disponibilidade. Propõe-se questionário (Apêndice)."),
]


def br(v, nd=0):
    s = f"{v:,.{nd}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def minutos(hhmm):
    h, m = map(int, hhmm.split(":"))
    return (h * 60 + m) if h >= 12 else (h * 60 + m + 24 * 60)


def hhmm(mins):
    mins %= 24 * 60
    return f"{mins // 60:02d}:{mins % 60:02d}"


def salvar_csv(nome, linhas, cab):
    with open(os.path.join(TAB, nome), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(cab)
        for l in linhas:
            w.writerow([br(x, 2) if isinstance(x, float) else x for x in l])


R = {}  # resultados

# ---------------------------------------------------------------- 1. Economia da hora parada
cap_h = DADOS["capacidade_hl_turno"][0] / 8
margem_hl = BENCH["rol_hl"][0][2022] - BENCH["custo_hl_2022"][0]
hora_teorica = cap_h * margem_hl
R["economia"] = {
    "capacidade_hl_h": cap_h, "margem_hl": round(margem_hl, 2),
    "receita_hora_teorica": round(cap_h * BENCH["rol_hl"][0][2022]),
    "hora_parada_margem_teorica": round(hora_teorica),
    "hora_parada_valorada": {f"{int(p*100)}%": round(hora_teorica * p) for p in (0.10, 0.25, 1.0)},
    "minuto_parado_margem_teorica": round(hora_teorica / 60),
}
oae_med = sum(DADOS["linha_antes_depois"][0]["OAE (%)"]) / 2 / 100
horas_ano = 8760 - 52 * 7
receita_ano = cap_h * horas_ano * oae_med * BENCH["rol_hl"][0][2022]
orc_atual = round(sum(r for _, r in DADOS["orc_l501"][0].values()) / 7 * 12)
R["economia"].update({"horas_operacao_ano": horas_ano, "oae_media": round(oae_med * 100, 2),
                      "receita_linha_estimada_ano": round(receita_ano),
                      "orcamento_atual_ano": orc_atual})

# ---------------------------------------------------------------- 2. Pessoal e custo-hora
enc = 1 + BENCH["encargos_mensalista"][0] / 100
custo_tec = BENCH["sal_tecnico"][0] * enc
custo_sup = 1.5 * custo_tec
h_prod = 220 * 0.85
custo_h_proprio = custo_tec / h_prod
preco_h_terceiro = BENCH["fator_k"][0] * BENCH["sal_tecnico"][0] / 220
quadro_atual = {"técnicos": 6, "supervisor": 1}
mo_atual = 12 * (6 * custo_tec + custo_sup)
R["pessoal"] = {
    "custo_mensal_tecnico": round(custo_tec, 2), "custo_mensal_supervisor": round(custo_sup, 2),
    "horas_produtivas_mes": h_prod, "custo_hora_produtiva_proprio": round(custo_h_proprio, 2),
    "preco_hora_terceiro": round(preco_h_terceiro, 2),
    "relacao_terceiro_proprio": round(preco_h_terceiro / custo_h_proprio, 2),
    "mao_de_obra_atual_ano": round(mo_atual),
}

# ---------------------------------------------------------------- 3. Plano padronizado ECX/DCX (HH)
# (componente, tarefa, tipo, responsável, frequência, vezes/mês, min, pessoas, critério)
PLANO = [
    ("Mesa e guias de garrafas", "Retirar cacos, tampas e restos de rótulo das guias e mesas", "Autônoma", "Operador", "A cada turno", 90, 10, 1, "Guias livres; sem garrafa tombada"),
    ("Cabeçote de tulipas", "Inspeção visual das tulipas/garras (rasgo, deformação, falta)", "Autônoma", "Operador", "A cada turno", 90, 5, 1, "Nenhuma tulipa rasgada; trocar ou abrir nota SAP"),
    ("Sensores", "Teste dos sensores de garrafa caída e de caixa incompleta com peça-teste", "Detectiva", "Operador", "A cada turno", 90, 5, 1, "Caixa incompleta deve ir ao refugo"),
    ("Proteções NR-12", "Teste dos intertravamentos das portas e da parada de emergência", "Detectiva", "Operador", "Diária", 30, 5, 1, "Máquina para ao abrir a porta"),
    ("Ar comprimido", "Conferir pressão no manômetro e drenar o filtro do FRL", "Autônoma", "Operador", "Diária", 30, 5, 1, "Pressão na faixa marcada; sem água no copo"),
    ("Transportadores de caixas", "Lubrificar correntes e reapertar guias (pontos sem contato com produto)", "Autônoma", "Operador", "Semanal", 4, 30, 1, "Correntes lubrificadas; guias firmes"),
    ("Cabeçote e placas-guia", "Inspeção detalhada e troca das placas-guia e tulipas fora do critério", "Preventiva", "Manutenção", "Semanal (parada)", 4, 60, 2, "Desgaste dentro do limite do fabricante"),
    ("Pórtico / eixos", "Tensão e alinhamento de correias dentadas e correntes; folga de cames e rolamentos", "Preventiva", "Manutenção", "Semanal (parada)", 4, 45, 2, "Tensão e folga dentro do padrão"),
    ("Mancais e guias lineares", "Lubrificação de mancais e guias lineares do pórtico", "Preventiva", "Manutenção", "Semanal (parada)", 4, 30, 1, "Graxa especificada; sem ruído"),
    ("Pneumática", "Inspeção de cilindros, válvulas e mangueiras; caça a vazamentos de ar", "Preventiva", "Manutenção", "Mensal", 1, 60, 1, "Sem vazamento audível"),
    ("Painel elétrico", "Limpeza, reaperto de bornes e inspeção visual", "Preventiva", "Manutenção", "Mensal", 1, 45, 1, "Bornes firmes; sem aquecimento"),
    ("Painel e motores", "Termografia do painel e dos motores", "Preditiva", "Terceiro", "Trimestral", 1 / 3, 60, 1, "ΔT < 10 °C entre fases"),
    ("Motorredutores", "Análise de vibração (rota) e de óleo dos redutores", "Preditiva", "Terceiro", "Trimestral", 1 / 3, 90, 1, "Vibração e óleo dentro dos alarmes"),
    ("Correias e rolamentos", "Troca programada de correias dentadas e rolamentos críticos", "Preventiva", "Manutenção", "Semestral", 1 / 6, 240, 2, "Troca por tempo (desgaste conhecido)"),
    ("Cabeçote completo", "Revisão geral do cabeçote (vedações, cilindros, tulipas)", "Preventiva", "Manutenção", "Anual", 1 / 12, 480, 2, "Recondicionar ou trocar"),
]
linhas_plano, hh = [], {"Operador": 0.0, "Manutenção": 0.0, "Terceiro": 0.0}
for comp, tarefa, tipo, resp, freq, vezes, mi, pes, crit in PLANO:
    hh_mes = vezes * mi * pes / 60 * 2  # ×2: ECX e DCX (mesma família de máquina)
    hh[resp] += hh_mes
    linhas_plano.append((comp, tarefa, tipo, resp, freq, mi, pes, round(hh_mes, 2), crit))
salvar_csv("plano_padronizado_ecx_dcx.csv", linhas_plano,
           ["componente", "tarefa", "tipo", "responsável", "frequência", "duração (min)", "pessoas", "HH/mês (ECX+DCX)", "critério"])
mttr_h = DADOS["linha_antes_depois"][0]["MTTR (min)"][1] / 60
macro_mes = (sum(DADOS["falhas_macro_ecx"][0].values()) + sum(DADOS["falhas_macro_dcx"][0].values())) / 2
hh_corretiva = macro_mes * mttr_h
hh_corretiva_meta = hh_corretiva * 0.6
R["plano"] = {"tarefas": len(PLANO), "hh_mes": {k: round(v, 1) for k, v in hh.items()},
              "hh_corretiva_mes_atual": round(hh_corretiva, 1), "hh_corretiva_mes_meta": round(hh_corretiva_meta, 1),
              "falhas_macro_mes_ecx_dcx": macro_mes,
              "fte_manutencao_ecx_dcx_atual": round((hh["Manutenção"] + hh_corretiva) / h_prod, 2),
              "fte_manutencao_ecx_dcx_meta": round((hh["Manutenção"] + hh_corretiva_meta) / h_prod, 2),
              "hh_operador_por_operador_mes": round(hh["Operador"] / DADOS["operadores_linha"][0], 1),
              "por_tipo": {t: sum(1 for p in PLANO if p[2] == t) for t in ("Autônoma", "Detectiva", "Preventiva", "Preditiva")}}
# resumo por tipo de manutenção (slide-resumo do plano): tarefas, quem executa, frequências e HH/mês (ECX+DCX)
_tipos = {}
for comp, tarefa, tipo, resp, freq, vezes, mi, pes, crit in PLANO:
    d = _tipos.setdefault(tipo, {"tarefas": 0, "responsavel": resp, "frequencias": [], "hh_mes": 0.0})
    d["tarefas"] += 1
    d["hh_mes"] += vezes * mi * pes / 60 * 2
    if freq not in d["frequencias"]:
        d["frequencias"].append(freq)
for d in _tipos.values():
    d["hh_mes"] = round(d["hh_mes"], 1)
R["plano"]["hh_mes_por_tipo"] = _tipos
R["plano"]["hh_planejado_total"] = round(sum(hh.values()), 1)
R["plano"]["corretiva"] = {"responsavel": "Manutenção (operador abre a nota no SAP)", "frequencia": "Quando falha",
                           "hh_mes_atual": round(hh_corretiva, 1), "hh_mes_meta": round(hh_corretiva_meta, 1),
                           "base": "falhas macro ECX+DCX/mês × MTTR da linha (Medeiros, 2025, p. 51–53, 67–69); meta −40% (P08)"}

# ---------------------------------------------------------------- 4. Criticidade (Tab. 7.1 e 7.2 do professor)
t71 = {"Importância estratégica (40)": (40, 0.8, "um pouco menor: linha de retornáveis, uma de cinco"),
       "Quantidade de produção (30)": (30, 1.0, "24 × 7 programado, capacidade especificada"),
       "Qualidade, segurança e meio ambiente (20)": (20, 1.0, "vidro, consumidor final, retornável"),
       "Perdas por falha (10)": (10, 1.0, f"R$ {br(hora_teorica)}/h ≈ US$ {br(hora_teorica/5.16)}/h > US$ 10 mil/h (câmbio médio 2022 ≈ R$ 5,16)")}
p71 = sum(p * f for p, f, _ in t71.values())
cls71 = "A" if p71 >= 90 else "B" if p71 >= 80 else "C" if p71 >= 60 else "D" if p71 >= 40 else "E"


def grau(p):
    return "I" if p >= 80 else "II" if p >= 60 else "III" if p >= 40 else "IV"


dm_med = {k: (DADOS["dm_set24"][0][k] + DADOS["dm_out24"][0][k]) / 2 for k in DADOS["dm_set24"][0]}
fal_med = {k: (DADOS["falhas_set24"][0][k] + DADOS["falhas_out24"][0][k]) / 2 for k in dm_med}
qual_forte = {"ECX", "ECH", "UIP", "PZ", "ROT1", "ROT2"}
crit = []
for k in dm_med:
    f_prod = 0.5 if k in ("ROT1", "ROT2") else 1.0
    f_q = 1.0 if k in qual_forte else 0.5
    f_det = 1.0 if dm_med[k] < 60 else 0.5 if dm_med[k] < 85 else 0.3
    f_uso = 1.0
    f_grupo = 1.0 if fal_med[k] > 4000 else 0.5 if fal_med[k] > 1500 else 0.3
    pts = 30 * f_prod + 20 * f_q + 10 * f_det + 30 * f_uso + 10 * f_grupo
    crit.append((k, round(dm_med[k], 1), round(fal_med[k]), f_prod, f_q, f_det, f_uso, f_grupo, round(pts), grau(pts)))
crit.sort(key=lambda r: (-r[8], r[1]))
salvar_csv("criticidade_tab72.csv", crit, ["máquina", "DM média set-out/24 (%)", "falhas/mês média", "produção ×", "qualidade/seg./amb. ×",
                                           "deterioração ×", "utilização ×", "grupo ×", "pontos", "grau"])
R["criticidade"] = {"tab71_pontos": p71, "tab71_classe": cls71,
                    "tab71_itens": {k: {"pontos": p, "fator": f, "justificativa": j} for k, (p, f, j) in t71.items()},
                    "tab72": [{"maquina": c[0], "dm": c[1], "falhas": c[2], "pontos": c[8], "grau": c[9]} for c in crit],
                    "regras_tab72": "produção ×1,0 se em série (rotuladoras em paralelo ×0,5); qualidade ×1,0 se a falha afeta produto/segurança diretamente; "
                                    "deterioração por DM (<60% grande, 60–85% médio, >85% pequeno); utilização ≥90% (24×7) para todas; "
                                    "grupo de trabalho ×1,0 se >4.000 falhas/mês, ×0,5 se >1.500, senão ×0,3"}

# ---------------------------------------------------------------- 5. GUT dos pontos de melhoria
GUT = [
    ("Disponibilidade da ECX/DCX de 45–55% (pior posto da linha)", 5, 5, 4, "Medeiros (2025), p. 51–53"),
    ("Aderência ao plano de manutenção de 67,69% (95 ordens pendentes)", 4, 4, 4, "Gois e Ribeiro (2022), p. 26"),
    ("Parada semanal sem programação definida; LLR esquecido", 4, 4, 3, "Medeiros (2025), p. 55, que chama o LLR de CIL"),
    ("OS corretivas crescentes: 612 (2018) → 996 (2021)", 4, 3, 4, "Gois e Ribeiro (2022), p. 23"),
    ("Orçamento de jan/22 estourado em 35,7% na linha", 3, 4, 3, "Gois e Ribeiro (2022), p. 27"),
    ("MTTR da linha piorou: 23,8 → 26,4 min", 3, 3, 3, "Medeiros (2025), p. 54, 69"),
    ("Garrafas tombadas e cacos nas guias (qualidade e segurança)", 4, 3, 2, "Treinamento técnico Ambev (V11)"),
]
gut = sorted([(p, g, u, t, g * u * t, f) for p, g, u, t, f in GUT], key=lambda r: -r[4])
salvar_csv("gut_pontos_melhoria.csv", gut, ["problema", "G", "U", "T", "GxUxT", "fonte"])
R["gut"] = [{"problema": p, "G": g, "U": u, "T": t, "nota": n, "fonte": f} for p, g, u, t, n, f in gut]

# ---------------------------------------------------------------- 6. Orçamento atual × proposto
corretiva_atual = orc_atual * 0.3086
anos = {
    "Atual": {"Materiais e serviços (orçamento da linha)": orc_atual, "Mão de obra própria": mo_atual},
    "Ano 1 (implantação)": {"Materiais e serviços (orçamento da linha)": orc_atual, "Mão de obra própria": mo_atual,
                            "Restauração ECX/DCX (único)": 120000, "Técnico PCM/confiabilidade": 12 * custo_tec,
                            "Preditiva ampliada": 228800 / 5, "Treinamento operadores": 16 * BENCH["trein_abtd_rs"][0]},
    "Ano 2 (regime)": {"Materiais e serviços (orçamento da linha)": orc_atual - 0.30 * corretiva_atual, "Mão de obra própria": mo_atual,
                       "Técnico PCM/confiabilidade": 12 * custo_tec, "Preditiva ampliada": 228800 / 5,
                       "Treinamento operadores": 16 * BENCH["trein_abtd_rs"][0]},
}
tot = {a: sum(v.values()) for a, v in anos.items()}
ganho_hl = 0.03 * horas_ano * cap_h
ganho = {f"{int(p*100)}%": round(ganho_hl * margem_hl * p) for p in (0.10, 0.25, 1.0)}
inc1 = tot["Ano 1 (implantação)"] - tot["Atual"]
inc2 = tot["Ano 2 (regime)"] - tot["Atual"]
R["orcamento"] = {
    "anos": {a: {k: round(x) for k, x in v.items()} for a, v in anos.items()},
    "totais": {a: round(x) for a, x in tot.items()},
    "incremento_ano1": round(inc1), "incremento_ano2": round(inc2),
    "incremento_ano1_pct": round(inc1 / tot["Atual"] * 100, 1), "incremento_ano2_pct": round(inc2 / tot["Atual"] * 100, 1),
    "corretiva_atual_estimada": round(corretiva_atual),
    "ganho_producao_hl_ano": round(ganho_hl), "ganho_margem_ano": ganho,
    "payback_meses_25pct": round(inc1 / (ganho["25%"] / 12), 1),
    "payback_meses_10pct": round(inc1 / (ganho["10%"] / 12), 1),
    "equilibrio_pp_oae_10pct": round(inc1 / (horas_ano * cap_h * margem_hl * 0.10 / 100), 2),
    "equilibrio_pp_oae_25pct": round(inc1 / (horas_ano * cap_h * margem_hl * 0.25 / 100), 2),
    "custo_fat_atual_pct_so_orcamento": round(orc_atual / receita_ano * 100, 2),
    "custo_fat_atual_pct_com_mo": round(tot["Atual"] / receita_ano * 100, 2),
    "custo_fat_ano2_pct": round(tot["Ano 2 (regime)"] / receita_ano * 100, 2),
    "real_planejado_jan22_pct": round(99723 / 73485 * 100, 1),
}
salvar_csv("orcamento_atual_proposto.csv",
           [(a, k, round(x)) for a, v in anos.items() for k, x in v.items()] + [(a, "TOTAL", round(t)) for a, t in tot.items()],
           ["cenário", "item", "R$/ano"])

# ---------------------------------------------------------------- 7. Terceirização
carga = h_prod  # 1 FTE de mecânica/elétrica da ECX/DCX
R["terceirizacao"] = {
    "custo_mensal_proprio_1fte": round(custo_tec, 2),
    "custo_mensal_terceiro_1fte": round(preco_h_terceiro * carga, 2),
    "diferenca_pct": round((preco_h_terceiro * carga / custo_tec - 1) * 100, 1),
    "preditiva_terceiro_ano": 228800 / 5,
    "recomendacao": "Terceirização seletiva: manter próprio o núcleo de mecânica/elétrica da ECX/DCX (carga contínua 24×7, conhecimento do equipamento, tempo de resposta); "
                    "manter terceirizadas a preditiva (equipamento especializado, uso trimestral) e as tarefas de apoio na parada semanal (retirada de caixas, limpeza pesada), "
                    "com contrato por resultado e não por homem-hora [A09 p4].",
}

# ---------------------------------------------------------------- 8. Parada semanal (Gantt / caminho crítico)
INICIO, FIM = minutos("23:00"), minutos("06:00")
# (id, atividade, área, início mínimo (corte ou predecessora), duração, equipe, origem)
ATIV = [
    ("A0", "Preparação: OS emitidas, kits separados, bloqueio de energia (LOTO)", "Geral", "22:30", 30, "PCM + supervisor", "proposta"),
    ("A1", "Limpeza da área DPL", "DPL", "DPL", 90, "operadores", "Medeiros p. 63"),
    ("A2", "Limpeza da área DCX", "DCX", "DCX", 180, "operadores", "Medeiros p. 63"),
    ("A3", "Preventiva DCX: cabeçote, placas-guia, correias, lubrificação", "DCX", "DCX", 150, "2 técnicos", "proposta"),
    ("A4", "Envio e limpeza dos tanques 1–4 da LGF", "LGF", "LGF", 240, "operadores", "Medeiros p. 63"),
    ("A5", "Limpeza das laterais da LGF", "LGF", "LGF", 150, "operadores", "Medeiros p. 63"),
    ("A6", "Garrafas falsas na ECH + graxa centralizada", "ECH", "ECH", 150, "operadores", "Medeiros p. 63"),
    ("A7", "Limpeza do transportador ECH–PZ", "ECH", "ECH", 90, "operadores", "Medeiros p. 63"),
    ("A8", "Régua do rolo de cola das rotuladoras", "ROT", "ROT2", 45, "operadores", "Medeiros p. 63"),
    ("A9", "Retirada de caixas no virador e magazine", "ECX", "ECX", 90, "parceiro (terceiro)", "Medeiros p. 63"),
    ("A10", "Preventiva ECX: cabeçote, placas-guia, correias, lubrificação", "ECX", "ECX", 120, "2 técnicos", "proposta"),
    ("A11", "Limpeza da área ECX (em paralelo com A10, por setores)", "ECX", "ECX", 150, "operadores", "Medeiros p. 63 (180 min, reduzido por paralelismo)"),
    ("A12", "Testes de partida ECX/DCX: sensores, intertravamentos, ciclo em vazio", "ECX", "A10", 20, "técnico + operador", "proposta"),
    ("A13", "Fundo de linha (5S e lubrificação centralizada em paralelo)", "Geral", "PL", 120, "operadores", "Medeiros p. 63 (fundo de linha 120 min; 5S e lubrificação centralizada, 30 min cada, por outra equipe)"),
    ("A14", "Abertura de notas e baixa das atividades no SAP", "Geral", "A12", 10, "PCM", "proposta (Medeiros p. 63 prevê 30 min no fim de cada bloco; baixa feita ao longo da parada)"),
]
ini, fim_, linhas_g = {}, {}, []
for aid, nome, area, dep, dur, eq, orig in ATIV:
    s = minutos(CORTES[dep]) if dep in CORTES else (fim_[dep] if dep in fim_ else minutos(dep))
    ini[aid], fim_[aid] = s, s + dur
    linhas_g.append((aid, nome, area, hhmm(s), hhmm(s + dur), dur, eq, FIM - (s + dur), orig))
crit_ids = [l[0] for l in linhas_g if l[7] <= 15]
salvar_csv("parada_semanal_gantt.csv", linhas_g, ["id", "atividade", "área", "início", "fim", "duração (min)", "equipe", "folga até 06:00 (min)", "origem"])
R["parada"] = {"janela": "23:00–06:00", "atividades": len(ATIV),
               "fim_mais_tarde": hhmm(max(fim_.values())), "folga_minima_min": min(l[7] for l in linhas_g),
               "caminho_critico": crit_ids, "cortes": CORTES,
               "achado": "Com o corte da ECX às 03:30, sobram 150 min até 06:00: a preventiva da ECX só cabe com OS e kits prontos antes da parada e com limpeza e manutenção em paralelo, por setores."}

# ---------------------------------------------------------------- 9. Indicadores: linha de base, meta e comparador
IND = [
    ("Disponibilidade da ECX (DM)", "%", "45,1–48,1 (set–out/24)", "≥ 60", "DCX −42% de falhas em 6 meses na mesma planta; ABRAMAN 2017: 81% no setor", "Mensal"),
    ("Falhas ECX + DCX", "falhas/mês", "9.536–10.286", "≤ 6.000 (−40%)", "DCX: 4.627 → 2.660 (Medeiros, 2025)", "Diário/mensal"),
    ("OAE da linha", "%", "45,86", "≥ 48,9 (+3 p.p.)", "Santos (2008): 43,32%; classe mundial: 85%", "Diário"),
    ("MTBF da linha", "h", "1,63", "≥ 2,0", "Cintra (2023): 4,88 → 9,98 h", "Mensal"),
    ("MTTR da linha", "min", "26,36", "≤ 20", "Cintra (2023): 26,82 → 15,72 min", "Mensal"),
    ("Execução do plano (MPA)", "%", "67,69 (jan/22) → 98,4 (jul/22)", "≥ 95 (meta do grupo)", "Gois e Ribeiro (2022): 98,4% em jul/22; indicador listado na A03 p16", "Semanal"),
    ("Execução do CIL", "%", "98,65", "≥ 90 (manter)", "Meta da planta (Medeiros, 2025)", "Semanal"),
    ("Backlog de manutenção", "semanas", "sem valor publicado", "≤ 2 (meta do grupo)", "fórmula de Kardec e Nascif (2009)", "Semanal"),
    ("Real / planejado do orçamento", "%", "135,7 (jan/22); 96,8 (fev–jul/22)", "95–105 (faixa do grupo)", "A08 p19: evitar desvio nos dois sentidos", "Mensal"),
    ("Custo de manutenção / faturamento", "%", f"{br(R['orcamento']['custo_fat_atual_pct_com_mo'], 2)} (estimado)", "monitorar", "ABRAMAN: 1,40% (A&B 2011), 4% (2017), 4,13% (Brasil)", "Anual"),
    ("Horas de treinamento por operador", "h/ano", "não medido", "≥ 26", "Ambev 2022: 26 h; ABTD: 24 h", "Anual"),
]
salvar_csv("indicadores_controle.csv", IND, ["indicador", "unidade", "linha de base", "meta 12 meses", "comparador", "frequência"])
R["indicadores"] = [dict(zip(["indicador", "unidade", "base", "meta", "comparador", "frequencia"], i)) for i in IND]

# ---------------------------------------------------------------- 10. Treinamento
TREIN = [
    ("M1", "Funcionamento da ECX/DCX e segurança (NR-12, bloqueio de energia)", 4, "sala + máquina", "Especialista da máquina"),
    ("M2", "Padrões de limpeza, inspeção e lubrificação (CIL/LLR) da ECX/DCX", 4, "na máquina", "Técnico dono do equipamento"),
    ("M3", "Inspeção sensorial, etiquetas e abertura de notas no SAP", 2, "na máquina", "Técnico dono do equipamento"),
    ("M4", "Testes detectivos: sensores, caixa incompleta, intertravamentos", 2, "na máquina", "Técnico dono do equipamento"),
    ("M5", "Troca de tulipas e ajustes simples (pequenos reparos)", 4, "na máquina", "Técnico dono do equipamento"),
    ("M6", "Solução de falhas recorrentes (micro paradas) e 5 porquês", 2, "sala", "Engenharia de manutenção"),
    ("M7", "Treinamento no trabalho (OJT) acompanhado pelo supervisor, com avaliação", 8, "na máquina", "Supervisor de produção"),
]
h_trein = sum(t[2] for t in TREIN)
salvar_csv("treinamento_operadores.csv", TREIN, ["módulo", "conteúdo", "horas", "local", "instrutor"])
R["treinamento"] = {"modulos": len(TREIN), "horas_por_operador": h_trein, "operadores": DADOS["operadores_linha"][0],
                    "horas_totais": h_trein * DADOS["operadores_linha"][0], "custo_ano": 16 * BENCH["trein_abtd_rs"][0],
                    "comparador": "Ambev 2022: 26 h/ano no operacional; ABTD: 24 h/ano na indústria"}

# ---------------------------------------------------------------- 10b. Quanto custa a manutenção autônoma (treinamento + rotina)
custo_op_mes = BENCH["sal_operador"][0] * enc
custo_op_h = custo_op_mes / 220  # hora paga: treinamento e rotina acontecem dentro da jornada
_tr = R["treinamento"]
_h_trein = _tr["horas_totais"]
_rot_hh_mes = R["plano"]["hh_mes"]["Operador"]
_hp25, _hp100 = R["economia"]["hora_parada_valorada"]["25%"], R["economia"]["hora_parada_margem_teorica"]
_trein_total = _h_trein * custo_op_h + _tr["custo_ano"]
_rot_ano = _rot_hh_mes * 12 * custo_op_h
_corr_lib = (R["plano"]["hh_corretiva_mes_atual"] - R["plano"]["hh_corretiva_mes_meta"]) * 12
R["custo_ma"] = {
    "custo_mensal_operador": round(custo_op_mes, 2), "custo_hora_operador": round(custo_op_h, 2),
    "treinamento_horas": _h_trein, "treinamento_custo_horas": round(_h_trein * custo_op_h),
    "treinamento_investimento_direto": _tr["custo_ano"], "treinamento_total": round(_trein_total),
    "rotina_hh_mes": _rot_hh_mes, "rotina_h_por_operador_mes": R["plano"]["hh_operador_por_operador_mes"],
    "rotina_hh_ano": round(_rot_hh_mes * 12), "rotina_custo_ano": round(_rot_ano),
    "total_ano1": round(_trein_total + _rot_ano),
    "treinamento_em_horas_de_parada_25pct": round(_trein_total / _hp25, 2),
    "treinamento_em_minutos_de_parada_100pct": round(_trein_total / _hp100 * 60),
    "total_ano1_em_horas_de_parada_25pct": round((_trein_total + _rot_ano) / _hp25, 2),
    "corretiva_liberada_hh_ano": round(_corr_lib), "corretiva_liberada_rs_ano": round(_corr_lib * custo_h_proprio),
    "nota": "A rotina usa o tempo dos operadores que já estão na linha (sem contratação); o investimento direto do treinamento já está no orçamento do ano 1. A corretiva liberada é efeito do programa inteiro (meta −40% de falhas, P08), não só da autônoma.",
}

# ---------------------------------------------------------------- 10c. Tarefas da gestão (plano de gestão da ECX/DCX)
# (processo, tarefa, categoria, responsável, frequência, vezes/mês, duração min, pessoas, saída/critério)
# Base: ritos e blocos do sistema de controle da seção 4.4.1 (aula 11); durações = proposta do grupo.
GESTAO = [
    ("Notas do SAP", "Triagem das notas da ECX/DCX e prioridade pela Tab. 7.2", "Planejamento e programação", "Técnico de planejamento", "Diária (dias úteis)", 22, 20, 1, "Nota classificada em até 24 h"),
    ("Carteira", "Atualizar a carteira em HH e o backlog da ECX/DCX", "Planejamento e programação", "Técnico de planejamento", "Semanal", 4, 60, 1, "Backlog ≤ 2 semanas"),
    ("Ordens de serviço", "Planejar as OS da parada: tarefa, HH, peças, ferramentas e bloqueio de energias", "Planejamento e programação", "Técnico de planejamento", "Semanal", 4, 120, 1, "OS emitidas antes da reunião semanal"),
    ("Kits", "Separar os kits por OS na véspera da parada, com o almoxarifado", "Planejamento e programação", "Técnico de planejamento", "Semanal", 4, 90, 1, "Kit completo junto à linha às 22:30"),
    ("Programação", "Programar a parada hora a hora, com caminho crítico", "Planejamento e programação", "Técnico de planejamento", "Semanal", 4, 60, 1, "Programação fechada na reunião semanal"),
    ("Troca de turno", "Passar as pendências da ECX/DCX ao turno seguinte", "Rotina de controle", "Supervisor de produção e operador", "Por turno", 90, 5, 2, "Pendência registrada no Smartcheck"),
    ("Reunião diária", "Falhas da ECX/DCX nas últimas 24 h, notas triadas e segurança", "Rotina de controle", "Supervisor, técnico dono e técnico de planejamento", "Diária (dias úteis)", 22, 15, 3, "Ação e dono para cada falha macro"),
    ("Reunião semanal", "Carteira, backlog, programação e kits; avaliação da parada anterior; execução do plano e do CIL", "Rotina de controle", "Técnico de planejamento e supervisores", "Semanal", 4, 60, 4, "Parada programada e aprovada"),
    ("Painel de indicadores", "Atualizar DM da ECX, MTBF, MTTR, execução do plano e real × planejado", "Análise de falhas e confiabilidade", "Técnico de planejamento", "Mensal", 1, 120, 1, "Painel publicado até o 3º dia útil"),
    ("Reunião mensal", "Analisar o painel e as falhas recorrentes com 5 porquês", "Análise de falhas e confiabilidade", "Supervisor, engenharia e técnico dono", "Mensal", 1, 120, 3, "Contramedida com prazo para cada falha recorrente"),
    ("Revisão do plano", "Revisar frequências e critérios do plano pelo histórico (MTBF, MTTR)", "Análise de falhas e confiabilidade", "Engenharia e técnico dono", "Trimestral", 1 / 3, 240, 2, "Plano revisado no SAP"),
    ("Auditoria do CIL", "Conferir na máquina a execução das tarefas autônomas e detectivas", "Pessoas, custos e padrões", "Supervisor de produção", "Semanal", 4, 30, 1, "Execução do CIL ≥ 90%"),
    ("Matriz de habilidades", "Atualizar o SKAP e acompanhar o OJT dos operadores", "Pessoas, custos e padrões", "Supervisor de produção", "Mensal", 1, 60, 1, "Operador habilitado antes de executar"),
    ("Orçamento", "Plano anual e orçamento da manutenção; custo sobre faturamento", "Pessoas, custos e padrões", "Gerência e engenharia", "Anual", 1 / 12, 960, 2, "Orçamento aprovado"),
    ("Revisão anual", "Revisar o plano padronizado e as horas de treinamento", "Pessoas, custos e padrões", "Engenharia e supervisor de manutenção", "Anual", 1 / 12, 480, 2, "Plano do ano seguinte aprovado"),
]
linhas_g2, cat_g = [], {}
for proc, tarefa, cat, resp, freq, vezes, mi, pes, saida in GESTAO:
    h = vezes * mi * pes / 60
    linhas_g2.append((proc, tarefa, cat, resp, freq, mi, pes, round(h, 2), saida))
    d = cat_g.setdefault(cat, {"tarefas": 0, "hh_mes": 0.0, "frequencias": [], "responsaveis": []})
    d["tarefas"] += 1; d["hh_mes"] += h
    if freq not in d["frequencias"]: d["frequencias"].append(freq)
    if resp not in d["responsaveis"]: d["responsaveis"].append(resp)
for d in cat_g.values():
    d["hh_mes"] = round(d["hh_mes"], 1)
salvar_csv("plano_gestao_ecx_dcx.csv", linhas_g2,
           ["processo", "tarefa", "categoria", "responsável", "frequência", "duração (min)", "pessoas", "HH/mês", "saída / critério"])
_hh_plan = sum(vezes * mi * pes / 60 for proc, t, c, resp, f, vezes, mi, pes, sd in GESTAO if "planejamento" in resp.lower() and resp.lower().startswith("técnico de planejamento") and pes == 1)
_hh_plan += 22 * 15 / 60 + 4 * 60 / 60  # participação do técnico de planejamento nas reuniões diária e semanal
R["gestao"] = {"tarefas": len(GESTAO), "hh_mes_total": round(sum(l[7] for l in linhas_g2), 1), "por_categoria": cat_g,
               "hh_tecnico_planejamento_mes": round(_hh_plan, 1),
               "pct_tecnico_planejamento": round(_hh_plan / h_prod * 100),
               "base": "ritos e blocos do sistema de controle (seção 4.4.1; Macarrão Junior, 2026, aula 11, slide 4); durações propostas pelo grupo"}

# ---------------------------------------------------------------- GRÁFICOS
def fig(w=10, h=5.2):
    f, ax = plt.subplots(figsize=(w, h))
    return f, ax


def save(f, nome):
    f.tight_layout()
    f.savefig(os.path.join(GRA, nome), dpi=200, transparent=False, facecolor="white")
    plt.close(f)


ordem = ["DPL1", "DCX", "LGF", "UIP", "ECH", "PZ", "ROT1", "ROT2", "ECX", "PL1"]
f, ax = fig()
x = range(len(ordem))
cores = [ERRO if k in ("ECX", "DCX") else TURQ for k in ordem]
ax.bar([i - 0.2 for i in x], [DADOS["dm_set24"][0][k] for k in ordem], 0.4, color=cores, alpha=0.55, label="set/24")
ax.bar([i + 0.2 for i in x], [DADOS["dm_out24"][0][k] for k in ordem], 0.4, color=cores, label="out/24")
for i, k in enumerate(ordem):
    ax.text(i + 0.2, DADOS["dm_out24"][0][k] + 1.5, br(DADOS["dm_out24"][0][k], 1), ha="center", fontsize=9, color=MARINHO)
ax.set_xticks(list(x)); ax.set_xticklabels(ordem); ax.set_ylim(0, 110); ax.set_ylabel("Disponibilidade de máquina (%)")
ax.set_title("Disponibilidade por máquina, Linha 101 (na ordem do fluxo)", color=MARINHO, loc="left", fontweight="bold")
ax.legend(frameon=False); ax.text(0, -0.16, "Fonte: Medeiros (2025, p. 51–53).", transform=ax.transAxes, fontsize=9, color=CINZA2)
save(f, "01_disponibilidade_por_maquina.png")

fs = sorted(DADOS["falhas_set24"][0].items(), key=lambda kv: -kv[1])
tot_f = sum(v for _, v in fs)
f, ax = fig()
ax.bar([k for k, _ in fs], [v for _, v in fs], color=[ERRO if k in ("ECX", "DCX") else TURQ for k, _ in fs])
ax2 = ax.twinx(); acc, c = [], 0
for _, v in fs:
    c += v; acc.append(c / tot_f * 100)
ax2.plot([k for k, _ in fs], acc, color=AMBAR, marker="o"); ax2.set_ylim(0, 105); ax2.set_ylabel("% acumulado")
ax2.spines["top"].set_visible(False)
ax.set_ylabel("Falhas por mês (micro + macro)")
ax.set_title(f"Pareto de falhas, Linha 101, set/24 (total {br(tot_f)})", color=MARINHO, loc="left", fontweight="bold")
ax.text(0, -0.16, "Fonte: Medeiros (2025, p. 51).", transform=ax.transAxes, fontsize=9, color=CINZA2)
save(f, "02_pareto_falhas.png")

f, ax = fig(8, 4.6)
os_ = DADOS["os_corretivas"][0]
ax.bar([str(a) for a in os_], list(os_.values()), color=[TURQ, TURQ, ERRO, ERRO])
for i, v in enumerate(os_.values()):
    ax.text(i, v + 20, br(v), ha="center", color=MARINHO, fontweight="bold")
ax.set_ylabel("OS corretivas por ano"); ax.set_title("OS corretivas da L501, 2018–2021", color=MARINHO, loc="left", fontweight="bold")
ax.text(0, -0.16, "Fonte: Gois e Ribeiro (2022, p. 23).", transform=ax.transAxes, fontsize=9, color=CINZA2)
save(f, "03_os_corretivas.png")

f, ax = fig(9, 4.6)
meses = list(DADOS["orc_l501"][0].keys())
ax.plot(meses, [DADOS["orc_l501"][0][m][0] / 1000 for m in meses], color=CINZA2, marker="o", label="Planejado")
ax.plot(meses, [DADOS["orc_l501"][0][m][1] / 1000 for m in meses], color=TURQ, marker="o", linewidth=2.5, label="Real")
ax.annotate("+35,7%", (0, 99.7), xytext=(0.3, 135), color=ERRO, fontweight="bold", arrowprops=dict(arrowstyle="->", color=ERRO))
ax.set_ylabel("R$ mil"); ax.set_ylim(0, 150); ax.legend(frameon=False)
ax.set_title("Orçamento de manutenção da L501, 2022", color=MARINHO, loc="left", fontweight="bold")
ax.text(0, -0.16, "Fonte: Gois e Ribeiro (2022, p. 27, 33).", transform=ax.transAxes, fontsize=9, color=CINZA2)
save(f, "04_orcamento_l501.png")

f, ax = fig(10, 4.4)
y = 0
for l in sorted(linhas_g, key=lambda l: ini[l[0]]):
    s, d = ini[l[0]], l[5]
    cor = AMBAR if l[8] == "proposta" else (ERRO if l[0] in crit_ids else TURQ)
    ax.barh(y, d, left=s, color=cor, edgecolor="white", alpha=0.8 if cor == ERRO else 1)
    ax.text(s + 3, y, l[1][:60], va="center", fontsize=7.5, color=MARINHO)
    y += 1
ax.axvline(FIM, color=ERRO, linestyle="--"); ax.axvline(INICIO, color=CINZA2, linestyle="--")
ticks = list(range(minutos("22:30"), minutos("06:30") + 1, 60))
ax.set_xticks(ticks); ax.set_xticklabels([hhmm(t) for t in ticks]); ax.set_yticks([]); ax.invert_yaxis()
ax.set_title("Parada semanal proposta (âmbar = atividade nova; vermelho = caminho crítico)", color=MARINHO, loc="left", fontweight="bold", fontsize=11)
ax.text(0, -0.12, "Fonte: atividades e cortes de Medeiros (2025, p. 63, lidos de figura); atividades novas: proposta do grupo.", transform=ax.transAxes, fontsize=8, color=CINZA2)
save(f, "05_parada_semanal_gantt.png")

f, ax = fig(9, 4.8)
itens = ["Materiais e serviços (orçamento da linha)", "Mão de obra própria", "Restauração ECX/DCX (único)", "Técnico PCM/confiabilidade", "Preditiva ampliada", "Treinamento operadores"]
cor_it = [TURQ, MARINHO, AMBAR, VERDE, "#0178E6", CINZA2]
base = [0] * 3
cen = list(anos.keys())
for it, cr in zip(itens, cor_it):
    vals = [anos[c].get(it, 0) / 1000 for c in cen]
    ax.bar(cen, vals, bottom=base, color=cr, label=it)
    base = [b + v for b, v in zip(base, vals)]
for i, c in enumerate(cen):
    ax.text(i, base[i] + 30, f"R$ {br(tot[c] / 1e6, 2)} mi", ha="center", fontweight="bold", color=MARINHO)
ax.set_ylabel("R$ mil por ano"); ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(1, 1))
ax.set_title("Orçamento de manutenção da linha: atual × proposto", color=MARINHO, loc="left", fontweight="bold")
ax.text(0, -0.14, "Fonte: Gois e Ribeiro (2022); premissas P04–P15 (spec/PREMISSAS.md).", transform=ax.transAxes, fontsize=8, color=CINZA2)
save(f, "06_orcamento_atual_proposto.png")

f, ax = fig(9, 4.4)
rot = ["Linha-caso\n(só orçamento)", "Linha-caso\n(com mão de obra)", "ABRAMAN 2011\nAlim. e Bebida", "ABRAMAN\nBrasil 95/07", "ABRAMAN 2017\nsetor"]
val = [R["orcamento"]["custo_fat_atual_pct_so_orcamento"], R["orcamento"]["custo_fat_atual_pct_com_mo"], 1.40, 4.13, 4.0]
ax.bar(rot, val, color=[TURQ, TURQ, CINZA, CINZA, CINZA])
for i, v in enumerate(val):
    ax.text(i, v + 0.08, br(v, 2) + "%", ha="center", color=MARINHO, fontweight="bold")
ax.axhspan(2, 5, color=AMBAR, alpha=0.12); ax.text(4.4, 2.1, "Wireman: 2–5%", ha="right", fontsize=9, color=MARINHO)
ax.set_ylabel("Custo de manutenção / faturamento (%)")
ax.set_title("Custo de manutenção sobre o faturamento: caso × comparadores", color=MARINHO, loc="left", fontweight="bold")
ax.text(0, -0.2, "Fontes: caso estimado (P02–P04); ABRAMAN apud Gonçalves Junior et al. (2015), Kardec e Nascif (2009) e Sandim (2021); Wireman (2004).", transform=ax.transAxes, fontsize=8, color=CINZA2)
save(f, "07_custo_faturamento.png")

f, ax = fig(7, 4.2)
ax.bar(["Técnico próprio\n(com encargos)", "Técnico terceiro\n(fator K)"], [custo_h_proprio, preco_h_terceiro], color=[TURQ, AMBAR])
for i, v in enumerate([custo_h_proprio, preco_h_terceiro]):
    ax.text(i, v + 0.6, "R$ " + br(v, 2) + "/h", ha="center", fontweight="bold", color=MARINHO)
ax.set_ylabel("R$ por hora produtiva")
ax.set_title("Custo da hora: próprio × terceirizado", color=MARINHO, loc="left", fontweight="bold")
ax.text(0, -0.18, "Fontes: Novo CAGED (2026); SINAPI-MG (2026); fator K (método TCU). Premissas P06, P16, P17.", transform=ax.transAxes, fontsize=8, color=CINZA2)
save(f, "08_terceirizacao_custo_hora.png")

f, axs = plt.subplots(1, 3, figsize=(11, 3.8))
for ax, (tit, caso, comp, un) in zip(axs, [("OAE / OEE (%)", (39.06, 45.86), [("Santos 2008\n(retornável)", 43.32), ("Classe\nmundial", 85.0)], "%"),
                                         ("MTBF (h)", (1.46, 1.63), [("Cintra 2023\nantes", 4.88), ("Cintra 2023\ndepois", 9.98)], "h"),
                                         ("MTTR (min)", (23.79, 26.36), [("Cintra 2023\nantes", 26.82), ("Cintra 2023\ndepois", 15.72)], "min")]):
    rr = ["Caso\nantes", "Caso\ndepois"] + [c[0] for c in comp]
    vv = list(caso) + [c[1] for c in comp]
    ax.bar(rr, vv, color=[TURQ, MARINHO, CINZA, CINZA])
    for i, v in enumerate(vv):
        ax.text(i, v * 1.02, br(v, 2), ha="center", fontsize=9, color=MARINHO)
    ax.set_title(tit, color=MARINHO, fontweight="bold"); ax.tick_params(axis="x", labelsize=8)
f.text(0.01, 0.01, "Fontes: Medeiros (2025, p. 54, 69); Santos (2008); Hansen (2006 apud Nascimento, 2019); Cintra (2023).", fontsize=8, color=CINZA2)
save(f, "09_comparadores_desempenho.png")

# ---------------------------------------------------------------- SAÍDAS
R["dados"] = {k: {"valor": v[0] if not isinstance(v[0], dict) else {str(a): b for a, b in v[0].items()}, "descricao": v[1], "fonte": v[2], "pagina": v[3]}
              for k, v in DADOS.items()}
R["bench"] = {k: {"valor": v[0] if not isinstance(v[0], dict) else {str(a): b for a, b in v[0].items()}, "descricao": v[1], "fonte": v[2]}
              for k, v in BENCH.items()}
R["premissas"] = [dict(zip(["id", "premissa", "valor", "justificativa"], p)) for p in PREMISSAS]
with open(os.path.join(OUT, "numeros.json"), "w", encoding="utf-8", newline="\n") as f:
    json.dump(R, f, ensure_ascii=False, indent=2)

md = ["# PREMISSAS (gerado por `ferramentas/calc.py` — não editar à mão)", "",
      "Toda premissa aparece no texto do relatório como premissa, com esta numeração. Comparadores externos: `caso/dados/benchmarks_calculos.csv`.", "",
      "| ID | Premissa | Valor | Fonte / justificativa |", "|---|---|---|---|"]
md += [f"| {p[0]} | {p[1]} | {p[2]} | {p[3]} |" for p in PREMISSAS]
with open(os.path.join(ROOT, "spec", "PREMISSAS.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(md) + "\n")

e, o, p, t = R["economia"], R["orcamento"], R["plano"], R["terceirizacao"]
print(f"hora parada (margem teórica): R$ {br(e['hora_parada_margem_teorica'])}/h; valorada 25%: R$ {br(e['hora_parada_valorada']['25%'])}/h")
print(f"receita estimada da linha: R$ {br(e['receita_linha_estimada_ano']/1e6, 1)} mi/ano; orçamento atual: R$ {br(o['totais']['Atual'])} (c/ MO)")
print(f"custo/faturamento: {o['custo_fat_atual_pct_so_orcamento']}% (só orçamento), {o['custo_fat_atual_pct_com_mo']}% (com MO)")
print(f"orçamento: ano1 +{o['incremento_ano1_pct']}% (R$ {br(o['incremento_ano1'])}); ano2 {o['incremento_ano2_pct']}% (R$ {br(o['incremento_ano2'])})")
print(f"ganho margem/ano 10/25/100%: {o['ganho_margem_ano']}; payback 25%: {o['payback_meses_25pct']} meses; 10%: {o['payback_meses_10pct']} meses")
print(f"plano: HH/mês {p['hh_mes']}; corretiva {p['hh_corretiva_mes_atual']} → {p['hh_corretiva_mes_meta']}; FTE ECX/DCX {p['fte_manutencao_ecx_dcx_atual']} → {p['fte_manutencao_ecx_dcx_meta']}")
print(f"terceirização: próprio R$ {br(t['custo_mensal_proprio_1fte'], 2)} × terceiro R$ {br(t['custo_mensal_terceiro_1fte'], 2)} ({t['diferenca_pct']}%)")
print(f"criticidade: Tab 7.1 = {p71} ({cls71}); Tab 7.2 top: {[(c[0], c[8], c[9]) for c in crit[:4]]}")
print(f"parada: fim {R['parada']['fim_mais_tarde']}, folga mínima {R['parada']['folga_minima_min']} min, crítico {crit_ids}")
print("ok")
