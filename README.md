# Programa de Confiabilidade da ECX/DCX — Gestão da Manutenção (ESEG, 2026)

Site do trabalho final (T1–T4) da disciplina de Gestão da Manutenção: estudo de caso **documental** em uma linha de envase de cerveja em garrafa retornável (Uberlândia-MG), com foco na encaixotadora/desencaixotadora.

- `index.html`: página do trabalho (fases, resultados, dados).
- `apresentacao/`: apresentação final interativa (HTML) e PDF.
- `relatorio/`: relatório completo em PDF (96 p., normas ESEG / NBR 6023).
- `dados/`: resultados (`numeros.json`, tabelas, gráficos) e dados do caso com fonte e página.
- `reproducao/`: script dos cálculos (`python -X utf8 reproducao/ferramentas/calc.py`, requer matplotlib).

## Publicar no GitHub Pages
Settings → Pages → *Build and deployment*: **Deploy from a branch**, branch `main`, pasta `/ (root)`.

## Limites
Trabalho acadêmico, sem visita à empresa e sem vínculo com a Ambev; não é página oficial da ESEG. Estimativas são premissas declaradas (`reproducao/spec/PREMISSAS.md`). Não estão no repositório: PDFs e textos de terceiros, material das aulas, vídeos (exibidos pelo YouTube) e a versão de sala da apresentação.

Gerado por `ferramentas/gerar_site.py` no projeto do grupo; não edite à mão.
