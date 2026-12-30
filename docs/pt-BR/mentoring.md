[English](../mentoring.md) | **Português**

# Guia de mentoria

Três níveis. Cada exercício diz o que uma boa resposta contém. Faça-os com os laboratórios abertos: quebre primeiro, explique depois.

## Engenharia sênior: tornar um serviço seguro

**1. Um fornecedor só aceita chave de API. Onde ela fica e quem a troca?**
Em um key vault, lida por uma identidade gerenciada. Durante a troca há duas chaves válidas, um dono com nome, uma data de expiração com alerta e um log de quem leu. A chave nunca está em uma configuração, uma imagem ou uma variável de pipeline.

**2. O Service Bus entrega uma mensagem duas vezes. O que acontece com o pagamento?**
Nada, porque o provedor recebe a chave do pedido, e não a da tentativa. Prove: rode `crash_after_charge` com `stable_key=False` e encontre as 20 cobranças a mais. Uma boa resposta também diz por que a detecção de duplicatas da fila não basta.

**3. Qual é a promessa de cada camada do lakehouse, em uma frase?**
Bronze: posso reprocessar tudo o que recebi. Silver: uma linha por coisa real. Gold: uma definição por métrica. Se uma camada não tem promessa, apague-a.

**4. Um relatório leva 40 segundos. O que você olha primeiro?**
Onde o tempo é gasto: consulta, modelo ou visuais. Depois, quantas consultas um clique dispara. Capacidade vem por último, porque mais capacidade esconde uma definição ruim.

**5. Exercício.** Em `lab_data.py`, duas pessoas apagam dois clientes diferentes ao mesmo tempo. Faça `forget` se repetir após um `Conflict`. O que precisa ser lido de novo, e o que pode ser reaproveitado?
*Boa resposta:* ler de novo a versão e os arquivos; nada calculado a partir da versão antiga pode ser reaproveitado. Compare com `append`, que pode manter seus arquivos.

## Principal engineer: fazer um sistema se recuperar

**1. Um cliente pede para ser apagado. Percorra as camadas.**
Bronze também, ou um reprocessamento traz a pessoa de volta. Depois as versões antigas: `VACUUM`, com seus 7 dias, e `REORG ... APPLY (PURGE)` para deletion vectors. Depois as cópias: exportações, features, caches, o modelo importado do relatório. Termine com uma prova, como faz `traces()`.

**2. Como voltar um modelo em cinco minutos?**
Guarde a última tabela de escores e mova o ponteiro. É uma gravação pequena. Uma boa resposta inclui quem pode fazer isso à noite e como as aplicações percebem.

**3. Os rótulos chegam 60 dias depois. O que você monitora até lá?**
Entradas, a proporção de cada decisão e a diferença para o modelo anterior nos mesmos clientes. Nada disso é qualidade, então diga isso. Mantenha um grupo pequeno sem o modelo, se o negócio permitir.

**4. A região caiu. O que você prometeu, e quanto custou?**
Dois números por serviço: quanto tempo e quantos dados. Zonas não respondem a essa pergunta. Comece pelo que o cliente ainda consegue fazer com a outra região: ler, comprar ou nada.

**5. Exercício.** Acrescente uma segunda região a um mapa de `maps.json`, com a mesma `release`. Depois ligue o erro.
*Boa resposta:* nada melhora. Publique primeiro em uma região, espere, compare resultados e não só saúde, e então continue. Essa espera é uma decisão de desenho, com custo.

**6. Exercício.** O laboratório de zonas usa 90 segundos para promover uma réplica. Quais três números do seu serviço você mediria para trocar esse valor?
*Boa resposta:* tempo para detectar, tempo para promover, tempo até os clientes se reconectarem. O último costuma ser o mais longo.

## Principal architect: decidir, e saber quando mudar

**1. Qual número faria você migrar para AKS?**
Nomeie o que o Container Apps não faz e o custo mensal disso. "Talvez a gente precise" não é um número. Inclua as pessoas: quem atualiza, quem está de plantão. Modos automáticos reduzem esse trabalho e não o eliminam.

**2. Quando o Microsoft Fabric é uma escolha melhor que o Databricks aqui?**
Quando a maioria dos usuários vive no Power BI, o time é pequeno e uma só capacidade é mais fácil de governar que vários serviços. Não quando o principal é engenharia pesada ou treino de modelos que já roda bem em outro lugar. Uma boa resposta diz o custo de sair.

**3. Finanças e vendas definem receita de formas diferentes. Quem decide?**
Uma pessoa com autoridade, por escrito, com data. A arquitetura oferece o lugar onde a definição mora. Se os dois números são necessários, ganham dois nomes.

**4. Como aposentar um relatório que alguém importante abre duas vezes por ano?**
Olhe o uso, converse com a pessoa, ofereça a resposta de outra forma e marque uma data. O custo de um relatório é a definição que precisa continuar viva por causa dele.

**5. Após uma queda no noticiário, a diretoria pede três zonas. O que você responde?**
Mostre o gráfico da [aplicação web](03-web-application.md): três zonas para a aplicação salvaram 0 requisições, porque o banco estava em uma. Pergunte a qual falha querem sobreviver. Então calcule o preço dessa.

**6. Exercício.** Pegue um diagrama real seu. Marque dependências fortes, dependências fracas, partes em uma só zona e a parte que pode publicar um erro para todas as outras. Escreva a ordem do reparo.
*Boa resposta:* cabe em uma página, tem uma pessoa ao lado de cada parte e já foi ensaiada uma vez.

## A mesma ideia em outros repositórios

Leia as duas decisões lado a lado. A ideia é a mesma, e os motivos não.

| Ideia | Aqui | Lá |
|---|---|---|
| Os leitores mudam com uma só gravação | [0003](adr/0003-table-log-with-conditional-write.md) | [Lakehouse de bebidas: escrever, auditar, publicar](https://github.com/sophie-pyxis/case-beverage-sales-lakehouse/blob/main/docs/pt-BR/adr/0005-write-audit-publish.md) |
| Repetir tem um só efeito | [0005](adr/0005-outbox-key-and-delivery-limit.md) | [Escore de crédito: uma chave pertence a um cliente](https://github.com/sophie-pyxis/case-ml-scoring-api/blob/main/docs/pt-BR/adr/0006-keys-belong-to-a-client.md) |
| A regra não conhece banco nem nuvem | [0002](adr/0002-ports-and-local-emulators.md) | [Escore de crédito: regras separadas dos adaptadores](https://github.com/sophie-pyxis/case-ml-scoring-api/blob/main/docs/pt-BR/adr/0005-rules-apart-from-adapters.md) |
| Uma palavra, um sentido | [0007](adr/0007-one-definition-and-a-dated-copy.md) | [SOPA: uma palavra, um sentido](https://github.com/sophie-pyxis/sopa-ontology-graph/blob/main/docs/pt/charter.md#p3-uma-palavra-um-sentido) |

**Compare.** Os laboratórios calculam o escore em lote primeiro, e o caso do escore de crédito responde na hora. Que pergunta do negócio faria você passar de um para o outro?

Que nível cada decisão teria na sua empresa, e quem aprovaria? O [guia de decisão](https://github.com/sophie-pyxis/adr_hub/blob/main/docs/pt-BR/decision-guide.md) do ADR Hub ajuda a responder.

O curso gratuito [Sopa Architecture Formation](https://sophie-pyxis.github.io/sopa-architecture-formation/pt/#casos) mostra as aulas que usam este repositório.
