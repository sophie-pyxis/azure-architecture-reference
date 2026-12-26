[English](../architecture.md) | **Português**

# Arquitetura deste repositório

**Em uma frase:** as regras de quatro arquiteturas de nuvem vivem em Python puro atrás de duas portas; assim, a mesma falha pode ser injetada e medida em memória, pelos protocolos da AWS e pelos protocolos da Azure.

## Visões, por leitor

A ISO/IEC/IEEE 42010 pede que cada visão responda às preocupações de um leitor definido. Estes são os leitores daqui:

| Leitor | Preocupação | Visão |
|---|---|---|
| Todos | Do que eu preciso, e minha conta está segura? | Contexto, abaixo |
| Engenharia | Onde está a regra e como eu a testo? | Contêineres, abaixo |
| Engenharia de dados | Quando um arquivo passa a valer? | [Sequência do commit](01-data-platform.md) |
| Engenharia de backend | Onde o dinheiro se perde ou é cobrado duas vezes? | [Fluxo, modelo de dados e estados](03-web-application.md) |
| Operação | O que para, e o que volta primeiro? | Reparo, abaixo, e o [simulador](https://sophie-pyxis.github.io/azure-architecture-reference/pt/#simulator) |
| Arquitetura | Qual arquitetura, e quando ela está errada? | [Decisão](../../README.pt-BR.md#as-quatro-arquiteturas) e as primeiras linhas de cada documento |

![Contexto](../img/pt/context.svg)

![Contêineres](../img/pt/containers.svg)

![Ordem do reparo](../img/pt/repair.svg)

O nível das figuras segue o modelo C4. Diagramas de implantação costumam parar em "duas regiões, as duas verdes". O artigo [C4 de implantação](https://dev.to/sophie-pyxis/c4-de-implantacao-desenhe-o-alcance-de-uma-falha-e-a-ordem-da-recuperacao-3k5d) explica o passo que costuma faltar, o alcance de uma falha e a ordem da recuperação:

![Duas regiões saudáveis com um publicador compartilhado](../img/dev/deployment.png)

*Duas regiões recebem a configuração de um só publicador. Ele pode enviar um erro às duas, e as duas seguem verdes.*

## Atributos de qualidade, com evidência

| Atributo | Como é alcançado | Evidência |
|---|---|---|
| Correção sob falha | Gravação condicional, outbox, chave, limite de entregas | `tests/test_lab_data.py`, `tests/test_lab_web.py` |
| Portabilidade | Duas portas, três adaptadores, um contrato | `tests/test_adapters.py` |
| Segurança de quem lê | Só endereços locais, perfis reais escondidos | `tests/test_isolation.py` |
| Repetibilidade | Sem relógio e sem aleatoriedade externa nos experimentos | `test_the_results_can_be_measured_again` |
| Honestidade dos documentos | Tabelas, figuras e páginas saem dos resultados | `tests/test_docs.py` |
| Segurança do servidor local | Escuta em 127.0.0.1, confere Host, tipo e tamanho | `tests/test_server.py` |

## Como o simulador pensa

[`maps.json`](../../src/archlab/maps.json) lista as partes de cada arquitetura. `needs` são dependências fortes: sem elas, a parte para. `uses` são fracas: sem elas, a parte responde com atraso, com dados antigos ou sem novas cópias. `pinned` marca a parte que o primeiro desenho costuma rodar em uma só zona. Quatro estados bastam:

`parado` > `saudável, mas errado` > `antigo ou limitado` > `funciona`

Python e a página têm cada um a sua cópia dessas regras. Um teste as compara nas 5.120 combinações.

O estado "saudável, mas errado" existe por causa de evidência. Um estudo de 597 quedas em 32 serviços populares aponta atualizações como a maior causa conhecida (16%) e conclui que redundância sozinha não ajuda quando a detecção, o failover ou a própria reserva falham.

## Relação com o método TOGAF

| Fase | O que este repositório oferece |
|---|---|
| A. Visão | A pergunta por trás de cada arquitetura, e quando ela está errada |
| B. Negócio | A promessa ao cliente: uma cobrança, um número com data, um apagamento de verdade |
| C. Sistemas de informação | Regras de dados e de aplicação, em código |
| D. Tecnologia | Nomes dos serviços em três nuvens |
| E. Oportunidades e soluções | Opções recusadas, com motivos |
| F. Planejamento da migração | Não coberto |
| G. Governança da implementação | Testes que barram uma mudança que quebra uma promessa |
| H. Gestão de mudanças | O sinal, em cada registro, de que é hora de rever a decisão |

BIAN é um mapa para bancos, então não tem lugar aqui.

## O que a emulação não reproduz

| Laboratório | Não reproduzido |
|---|---|
| Plataforma de dados | Parquet, checkpoints, permissões do catálogo, custo das requisições |
| Acesso privado | Rotas, firewalls, DNS on-premises, caches de DNS |
| Machine learning | Treino, drift, tempo de carga de um modelo |
| Aplicação web | Failover real, pools de conexão, throttling, o emulador do Service Bus |
| Business intelligence | Memória de um modelo semântico, limites de capacidade, Direct Lake |
| Todos | Permissões, cotas, latência, preço |

Moto e Azurite são bons em protocolos e fracos em limites. Um teste verde aqui diz que a regra está certa. Não diz que a sua conta está bem configurada.

## O caminho até uma nuvem real

Não há código de infraestrutura aqui, de propósito: ninguém o aplicou, e ele seria uma afirmação sem evidência. Se você levar um laboratório para uma conta, siga esta ordem: primeiro identidade e DNS privado, depois o banco com a réplica, depois a fila com as dead letters, depois a aplicação. É a ordem do reparo, e também a da construção. Então repita a falha do laboratório e compare os números.
