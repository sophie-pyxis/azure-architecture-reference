[English](../02-machine-learning.md) | **Português**

# Machine learning

**Decisão:** calcular escores em lote e publicar uma tabela. Acrescentar um endpoint só quando a resposta depende de algo que o usuário acabou de fazer.

**Quando isto está errado:** fraude, busca ou qualquer decisão tomada durante a requisição. Comece pelo endpoint.

![Tabela e endpoint na mesma queda](../img/pt/02-machine-learning.svg)

## Quebre

O laboratório ([`lab_ml.py`](../../src/archlab/lab_ml.py)) para as máquinas de escore das 02:00 às 08:00, justamente quando o job da noite deveria rodar.

| Mesma queda | Tabela | Endpoint |
|---|---|---|
| Leituras respondidas, de 24.000 | 24.000 | 18.000 |
| Resposta mais antiga | 30 horas | atual, ou nenhuma |

Depois ele pergunta quando a tabela deixa de bastar. Conte as decisões que fatos novos mudariam:

![Decisões erradas por proporção de clientes ativos](../img/pt/stale.svg)

Com 1% dos clientes ativos durante o dia, 34 de 10.000 decisões estão erradas. Com 50%, são 1.652. Esse número, multiplicado pelo custo de uma decisão errada, paga ou não paga o endpoint.

**A armadilha da validação.** Um modelo com dois pesos trocados grava uma tabela completa. A checagem que conta linhas o aceita, e 1.654 de 10.000 decisões saem erradas. Só a comparação com o que aconteceu de fato o encontra. A volta é uma gravação pequena: o ponteiro retorna à última versão, que ainda existe.

**O que o laboratório não mostra:** treino, drift, o tempo de carregar um modelo grande e o preço de máquinas ociosas.

## Recusado, e por quê

| Opção | Por que não, aqui |
|---|---|
| Retreinar a cada alerta de drift | Drift nas entradas não é queda de qualidade. Olhe primeiro o resultado |
| Do notebook para produção, à mão | Ninguém consegue repetir o modelo que tomou a decisão |
| Um endpoint por modelo como padrão | Paga por máquinas ociosas e cria mais um plantão |
| Sobrescrever a tabela de escores | Uma execução ruim destrói a última boa resposta |

## Perguntas para mentoria

1. Os rótulos chegam 60 dias depois. O que você monitora até lá?
2. Quais features vazaram o futuro no seu último projeto?
3. Como voltar um modelo em cinco minutos?

O que uma boa resposta contém: [guia de mentoria](mentoring.md). Registro da decisão: [0004](adr/0004-score-in-batch-first.md). Fontes: [referências](references.md).
