# Sprint 4 – Cluster Computing: documentação final da solução neuromórfica

FIAP · Inteligência Artificial · 2º semestre de 2026 · Challenge Forzy

| Nome | RM |
|---|---|
| Arthur Baptista dos Santos | 565346 |
| João Pedro de Moura Dutra Franco | 561738 |
| Nelson Félix Neto | 565603 |

**Relatório final (entregável):** [`Sprint4_Cluster_Relatorio_Final.pdf`](Sprint4_Cluster_Relatorio_Final.pdf) (fonte: [`relatorio_final_cluster.md`](relatorio_final_cluster.md))

## Resumo

Memória local inspirada em memristor (virtual) sobre o histórico real da bancada Forzy (7.183 registros, cerca de 4 h). Na Sprint 4 não criamos modelo novo:

- **reproduzimos** a Sprint 3, e os números bateram exatamente;
- **corrigimos** a métrica "% do tempo em alerta": ela era calculada como % de *registros*, mas a amostragem do histórico é irregular. Em tempo real, os valores passam a ser A 53,1%, B 18,5% e C 10,8%;
- **consolidamos** os resultados por episódio: os 3 ajustes detectam os 5 trechos acima de 4,5 mm/s, e o B leva no máximo 7 s.

A recomendação continua sendo o **Ajuste B** (limiar 45 / acúmulo 0,06 / esquecimento 0,004).

## Estrutura

| Pasta / arquivo | Conteúdo |
|---|---|
| `Sprint4_Cluster_Relatorio_Final.pdf` | Relatório final |
| `sprint3/` | Entrega da Sprint 3 (notebook, relatório .docx) + histórico Forzy usado |
| `evidencias/` | Figuras da Sprint 3 e da Sprint 4, `consolidacao_sprint4.py` e `resultados_consolidados.json` |

Reproduzir as figuras da Sprint 4: `python evidencias/consolidacao_sprint4.py sprint3/historico_forzy_2026-05-19.csv`
