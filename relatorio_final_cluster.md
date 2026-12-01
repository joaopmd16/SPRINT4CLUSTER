::capa Sprint 4 – Documentação Final da Solução Neuromórfica | Cluster Computing · Challenge Forzy;Memória local memristiva (virtual) sobre dados reais de vibração | Arthur Baptista dos Santos – RM 565346;João Pedro de Moura Dutra Franco – RM 561738;Nelson Félix Neto – RM 565603 | 2º semestre de 2026

# 1. Identificação e síntese do projeto

- **Equipe:** Arthur Baptista dos Santos (RM 565346), João Pedro de Moura Dutra Franco (RM 561738) e Nelson Félix Neto (RM 565603).
- **Ativo monitorado:** bancada bomba-motor da Forzy (TAG P-201A), com 2 sensores IO-Link que medem velocidade de vibração (mm/s RMS), aceleração (g RMS) e temperatura (°C).
- **Objetivo:** avaliar, por simulação, uma **memória local inspirada em memristor** que acumule evidência de desvio no próprio sensor ou gateway, em vez de mandar o tempo todo o dado bruto para a nuvem.
- **Entrega usada como comparação:** Sprint 3 (`sprint3/Relatorio_Sprint3_Forzy.docx` e `sprint3/sprint3.ipynb`, nesta mesma entrega).

**O que conta como "avanço" neste relatório.** O enunciado não pede código, modelo ou simulação nova, e não criamos nenhum. Na Sprint 4 fizemos três coisas com o mesmo notebook, os mesmos dados e os mesmos ajustes da Sprint 3:

1. **reproduzimos** a simulação;
2. **corrigimos** uma métrica que estava sendo lida de forma errada;
3. **consolidamos** os resultados por episódio.

Ao longo do texto deixamos separado o que é **[resultado]**, o que é **[interpretação]** e o que é **[proposta]**.

# 2. Referência à Sprint 3 e quadro comparativo

## 2.1 Situação na Sprint 3 (resumo)

- **Dados:** o histórico real `History_32026-05-19T11-46-10-920.csv`, com 7.183 registros de 11:46 a 15:43 do dia 19/05/2026 (cerca de 4 h). Usamos o "pior caso" de cada instante, ou seja, o maior valor entre os sensores 1 e 2.
- **Baseline e índice de evidência (0–100):** normalização robusta por quantis, com o percentil 20 como referência e o percentil 90 como valor crítico. Pesos: vibração 55%, aceleração 30% e temperatura 15%. As referências obtidas foram vibração 0,04 → 6,94 mm/s, aceleração 0,00 → 0,52 g e temperatura 34 → 43 °C.
- **Memristor virtual:** o estado vai de 0 a 1. Ele acumula quando o índice passa do limiar e esquece aos poucos quando o índice cai. Abaixo de 0,30 é normal, de 0,30 a 0,70 é atenção, e a partir de 0,70 é anomalia.

| Ajuste | Limiar | Acúmulo | Esquecimento | 1ª atenção | 1ª anomalia | % em alerta* |
|---|---|---|---|---|---|---|
| A – sensível | 35 | 0,08 | 0,002 | 11:48:50 | 11:48:55 | 75,8% |
| B – intermediário | 45 | 0,06 | 0,004 | 11:48:53 | 11:48:59 | 57,3% |
| C – conservador | 55 | 0,04 | 0,006 | 11:48:59 | 11:49:10 | 41,7% |

\*Na Sprint 3 esse valor foi chamado de "% do tempo". A seção 2.2 mostra por que isso estava errado.

## 2.2 Avanços até a versão final

**(1) Reprodução – [resultado].** Rodamos de novo as funções do notebook da Sprint 3 sobre o mesmo histórico, sem mudar nenhum parâmetro. Os números bateram **exatamente**: os mesmos quantis, os mesmos horários de atenção e anomalia e os mesmos percentuais. A evidência está em `evidencias/resultados_consolidados.json`. Isso mostra que os resultados da Sprint 3 são reprodutíveis.

**(2) Correção de interpretação – [resultado + interpretação].** O notebook calcula o "% de tempo em alerta" como `status.isin([...]).mean()`, ou seja, a **porcentagem de registros**. Só que o histórico **não tem amostragem regular**: o intervalo mediano entre leituras é de 0,6 s, mas chega a 228 s nos trechos parados, porque o equipamento grava mais quando o sinal muda. Os eventos, então, têm muito mais registros do que o tempo que duram. Quando pesamos cada registro pelo tempo até a próxima leitura, os números mudam bastante:

| Ajuste | % de registros (Sprint 3) | % do **tempo real** (Sprint 4) | % do tempo real em anomalia |
|---|---|---|---|
| A | 75,8% | **53,1%** | 13,1% |
| B | 57,3% | **18,5%** | 10,1% |
| C | 41,7% | **10,8%** | 8,4% |

![Mesma simulação da Sprint 3 medida de duas formas](evidencias/sprint4_registros_vs_tempo.png)

Para comparar: a vibração fica acima do limite de alarme da ISO 10816 (4,5 mm/s) em **8,5%** do tempo. O Ajuste C fica bem perto disso, o B um pouco acima, e o A fica em alerta durante mais da metade do período.

**(3) Consolidação por episódio – [resultado].** Na Sprint 3 só comparamos a primeira detecção. Agora medimos os ajustes em **todos os trechos** em que a vibração passa de 4,5 mm/s. São 5 trechos, porque o segundo "evento" da Sprint 3 na verdade são dois picos, às 12:17 e às 12:21.

| Trecho > 4,5 mm/s | Duração | Atraso A / B / C (s) | Volta ao normal depois do fim: A / B / C (min) |
|---|---|---|---|
| 11:48:46–11:51:41 | 2,9 min | 4 / 7 / 13 | 49,1 / 2,3 / 0,0 |
| 12:16:55–12:17:13 | 0,3 min | 0 / 3 / 13,5 | 23,6 / 7,4 / 0,2 |
| 12:21:23–12:21:58 | 0,6 min | 0 / 0 / 10 | 18,9 / 2,6 / 1,6 |
| 13:12:36–13:15:18 | 2,7 min | 1 / 5,3 / 11 | 71,1 / 6,4 / 1,6 |
| 13:44:36–14:00:29 | 15,9 min | 0 / 2,5 / 8,5 | 26,0 / 6,2 / 1,8 |

**Os três ajustes detectaram os 5 trechos.** O atraso do B foi de no máximo 7 s, e ele volta ao normal entre 2 e 7 min depois. O A continua em alerta por 19 a 71 min depois de a vibração já ter baixado. Somando, o A fica **103 min em alerta fora dos episódios**, contra 22 min do B e 5 min do C.

## 2.3 Quadro comparativo obrigatório

| Elemento | Na Sprint 3 | Na versão final / evidência |
|---|---|---|
| **Dados e baseline** | Histórico real com 7.183 registros; pior caso entre S1 e S2; quantis 20/90; pesos 55/30/15 | **Mantido.** Reproduzido sem mudança (`resultados_consolidados.json`). O que foi documentado de novo é a **amostragem irregular** do histórico |
| **Ajustes A, B e C** | A = 35/0,08/0,002; B = 45/0,06/0,004; C = 55/0,04/0,006. Alerta em 75,8%, 57,3% e 41,7% dos registros | Parâmetros **mantidos**. A conclusão "A antecipa e C é mais estável" **continua valendo**. O que **mudou** é o tamanho dos números: em tempo real são 53,1%, 18,5% e 10,8% |
| **Alertas operacionais** | 1ª atenção às 11:48:50 (A), 11:48:53 (B) e 11:48:59 (C); "4 eventos" | **5 trechos** acima de 4,5 mm/s, todos detectados pelos três ajustes. Atraso: A 0–4 s, B 0–7 s, C 8–14 s. Volta ao normal: A 19–71 min, B 2–7 min, C 0–2 min (Fig. 2) |
| **Recomendação técnica** | Ajuste B como ponto de partida | **Mantida e reforçada.** O B detecta tudo com até 7 s de atraso e fica só 22 min em alerta fora dos episódios, contra 103 min do A. O C serve para ativos menos críticos |
| **Limitações** | Sem rótulo de falha; só 4 h de dados; pesos didáticos; memristor virtual | Continuam valendo, e somamos mais uma: **o esquecimento é por amostra, não por segundo** (seção 4) |

\pagebreak

# 3. Resultados e diferenciais

![Sprint 3 – índice de evidência (entrada do memristor) ao longo do tempo](evidencias/sprint3_indice_evidencia.png)

![Sprint 4 – estados A, B e C com os trechos acima de 4,5 mm/s sombreados](evidencias/sprint4_estados_episodios.png)

- **[resultado] Comportamento dos sensores:** os sensores S1 e S2 vibram praticamente igual. O S2 é cerca de 5,5 °C mais quente, com média de 37,4 °C contra 31,9 °C (gráficos da Sprint 3 em `evidencias/sprint3_velocidade.png` e `sprint3_aceleracao.png`).
- **[resultado] Antecipação x estabilidade:** veja a tabela da seção 2.2. O A é o mais rápido (atraso de até 4 s), mas fica "preso" em alerta. O C é o mais estável, mas reage de 8 a 14 s depois.
- **[interpretação] Ajuste recomendado: B.** Ele tem o melhor equilíbrio: detecta todos os episódios em poucos segundos e não gera fadiga de alarme.
- **[resultado] Diferencial da memória local:** o ajuste B muda de status só **20 vezes** em quase 4 horas, enquanto o histórico tem 7.183 leituras de 6 variáveis. Se o gateway mandasse só as **mudanças de status e o estado (0 a 1)**, o volume enviado cairia **mais de 99%**. E o contexto não se perde, porque a memória "lembra" do episódio recente, coisa que um limite fixo não faz.

# 4. Limitações, pendências e melhorias

**Limitações e pendências [não realizado]:**

| Item | Motivo | Impacto nas conclusões |
|---|---|---|
| Não há rótulo de falha confirmado pela Forzy | Dados fornecidos assim | Os alertas são **desvios operacionais**, não provam desalinhamento nem defeito |
| Só 4 h de histórico, de um único dia | Dados disponíveis | Não dá para avaliar degradação lenta nem repetibilidade |
| Pesos e quantis escolhidos de forma didática | Escopo da disciplina | O ajuste recomendado vale para esta bancada, não é uma regra geral |
| **O esquecimento é por amostra, não por segundo** | Herdado do notebook | Como a amostragem é irregular, a memória esquece mais devagar nos trechos parados. Isso ajuda a explicar a persistência longa do Ajuste A |
| O memristor é virtual, não um hardware | Não tínhamos dispositivo | Consumo, ruído e deriva de um memristor real não foram avaliados |

**Melhorias futuras priorizadas [proposta]:**

1. **Esquecimento por tempo** (`estado = estado · (1 − esq)^Δt`). *Benefício:* o comportamento fica igual com qualquer taxa de amostragem. *Requisito:* mudar uma linha da simulação e calibrar `esq` em s⁻¹.
2. **Validar com eventos rotulados da Forzy**, como ordens de manutenção ou testes com desbalanceamento induzido. *Benefício:* dá para medir acertos e falsos alarmes de verdade. *Requisito:* histórico mais longo e registro dos eventos.
3. **Rodar o ajuste B num gateway de borda** (ESP32 ou Raspberry Pi), mandando só as transições por MQTT. *Benefício:* comprovar a redução de tráfego na prática. *Requisito:* o nó IoT que já existe no projeto e um broker MQTT.

**Ir além (opcional) [proposta, não implementada]:** levar a memória local para a **borda**, como camada de pré-processamento real. O ESP32 do projeto IoT (que já lê a bancada) calcularia o índice de evidência e o estado do memristor (Ajuste B, esquecimento por tempo) e publicaria via MQTT **só** as mudanças de status e o estado a cada minuto, em vez das leituras brutas. *Por que é factível:* o cálculo tem poucas operações por amostra e cabe no ESP32, e o hardware e a coleta já existem no projeto. *Como validar:* rodar em paralelo com o envio bruto por 1 semana e comparar volume de dados, horários de alerta e consumo.

# 5. Conclusão

**Estágio real:** é uma **prova de conceito em simulação**, sobre dados reais de uma bancada. Ela está reprodutível e agora usa uma métrica de tempo correta. A recomendação do **Ajuste B (45 / 0,06 / 0,004)** continua de pé e ficou com evidência mais forte: ele detecta os 5 trechos de vibração alta com até 7 s de atraso e passa 18,5% do tempo em alerta, que é próximo dos 8,5% de tempo real acima do limite da ISO. **O que a Forzy poderia validar na próxima etapa:** rodar o ajuste B no gateway em paralelo com o monitoramento atual por algumas semanas, comparar os alertas com as manutenções reais e medir a redução de tráfego.

**Anexos nesta entrega:** a Sprint 3 original (`sprint3/`), as figuras da Sprint 3 e da Sprint 4 (`evidencias/`), o script de consolidação (`evidencias/consolidacao_sprint4.py`) e os números (`evidencias/resultados_consolidados.json`).
