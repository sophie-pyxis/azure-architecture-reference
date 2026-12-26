[English](../../adr/0003-table-log-with-conditional-write.md) | **Português**

# 0003. Um log de tabela com gravação condicional

**Status:** aceito, 26 de dezembro de 2026.

## Contexto

Armazenamentos de objetos gravam um arquivo de forma atômica, mas não vários. Um job que cai no meio deixa meio dia de dados para quem lê, e a nova execução conta linhas duas vezes: 2.500 em vez de 2.000 no laboratório.

## Decisão

Um arquivo de dados só vale quando uma entrada do log da tabela o cita. A entrada recebe o próximo número e é gravada "só se não existir". É a ideia do Delta Lake. O nome do job está na entrada, então o mesmo job duas vezes conta uma só.

## Opções recusadas

| Opção | Por que não |
|---|---|
| Uma pasta sem log | Leitores veem metade de um job |
| Um serviço de lock ao lado do armazenamento | Mais um serviço que pode falhar; só era necessário no S3 antes de agosto de 2024 |
| Um banco para os metadados | Boa escolha para muitas tabelas, mas esconde a ideia em um laboratório |

## Consequências

Um append que perde a corrida tenta de novo sem regravar arquivos. Um apagamento precisa recomeçar da versão nova. Arquivos antigos ficam até a limpeza, o que importa em pedidos de apagamento de uma pessoa.

## Sinal de que é hora de mudar

Muitos escritores perdem corridas o dia todo. Então junte gravações pequenas ou use um catálogo que coordene os commits.
