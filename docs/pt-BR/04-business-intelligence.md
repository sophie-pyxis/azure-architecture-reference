[English](../04-business-intelligence.md) | **Português**

# Business intelligence

**Decisão:** definir cada métrica uma só vez em um modelo semântico sobre tabelas gold, responder com uma cópia que mostra a idade e comprar capacidade depois de medir o uso real.

**Quando isto está errado:** cinco pessoas leem três relatórios. Licenças por usuário e modo de importação bastam.

![Uma definição, duas formas de responder](../img/pt/04-business-intelligence.svg)

## Quebre

O laboratório ([`lab_bi.py`](../../src/archlab/lab_bi.py)) tem 10.000 vendas inventadas, com devoluções e cancelamentos.

**Três definições honestas de receita** para a mesma região dão 238.329, 237.485 e 228.328. Ninguém está mentindo: uma esquece as devoluções, outra mantém vendas canceladas, a terceira não erra em nenhuma das duas. A reunião acaba quando a regra existe em um só lugar.

**Um dia de trabalho** com 4.000 cliques e o warehouse fora por duas de oito horas:

| | Consulta direta | Cópia, atualizada a cada hora |
|---|---|---|
| Consultas ao warehouse | 3.000 | 24 |
| Cliques com erro | 1.000 | 0 |
| Idade da resposta mais antiga | 0 | 3 horas, e o relatório precisa dizer isso |

Oito atualizações por dia é o limite do modo de importação com licença Pro; capacidades Premium e Fabric permitem 48.

**A armadilha do cache.** Um cache que esquece quem perguntou mostra a um gerente a receita de outra região em 750 de 1.000 respostas. A consulta estava certa e a segurança por linha funcionou. A chave do cache não continha o papel do usuário.

**O que o laboratório não mostra:** a memória de um modelo semântico, o throttling de uma capacidade, Direct Lake e o preço de cada escolha.

## Recusado, e por quê

| Opção | Por que não, aqui |
|---|---|
| Um modelo por relatório | Dois diretores chegam com duas receitas |
| DirectQuery em tudo | Cada clique vira uma consulta no warehouse, e uma conta |
| A maior capacidade, por garantia | Comece pequeno, leia as métricas de capacidade e ajuste |
| Uma cópia silenciosa | Um número antigo sem data é pior que um erro |

## Perguntas para mentoria

1. Finanças e vendas definem receita de formas diferentes. Quem decide?
2. Um relatório leva 40 segundos. O que você olha primeiro?
3. Como aposentar um relatório que alguém importante abre duas vezes por ano?

O que uma boa resposta contém: [guia de mentoria](mentoring.md). Registro da decisão: [0007](adr/0007-one-definition-and-a-dated-copy.md). Fontes: [referências](references.md).
