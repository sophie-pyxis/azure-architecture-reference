[English](../../adr/0002-ports-and-local-emulators.md) | **Português**

# 0002. Duas portas e emuladores locais

**Status:** aceito, 26 de dezembro de 2026.

## Contexto

Regras que só rodam em um substituto podem valer só ali. Uma conta real não é aceitável: exige segredos, custa dinheiro, e um erro pode alcançar dados reais.

## Decisão

Os laboratórios conhecem duas portas: armazenamento de objetos e fila. A memória é o padrão. O [moto](https://docs.getmoto.org/) roda nos testes e na demo e fala S3 e SQS. O Azurite é opcional e fala Blob e Queue Storage. `isolation.py` esconde perfis reais da AWS e recusa qualquer endereço fora deste computador.

## Opções recusadas

| Opção | Por que não |
|---|---|
| LocalStack ou Docker Compose | Nem todo computador tem Docker; a promessa é "só Python" |
| Os decoradores do moto, sem o servidor | Substituem a biblioteca e não o protocolo, então testam menos |
| O emulador do Service Bus | Exige contêiner; o Queue Storage mostra o que falta quando não há dead letters |
| Uma conta de teste compartilhada | Um segredo, uma conta a pagar e um risco |

## Consequências

Um teste de contrato roda em três armazenamentos e três filas. Os adaptadores são pequenos. Limites e permissões das nuvens ficam sem teste, e os documentos dizem isso.

## Sinal de que é hora de mudar

Um emulador e o serviço divergem em algo de que um laboratório depende. O [registro 0008](0008-google-cloud-in-the-maps-only.md) é um exemplo.
