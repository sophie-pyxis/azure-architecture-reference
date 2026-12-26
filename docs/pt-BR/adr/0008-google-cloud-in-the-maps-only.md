[English](../../adr/0008-google-cloud-in-the-maps-only.md) | **Português**

# 0008. Google Cloud nos mapas, não nos testes

**Status:** aceito, 26 de dezembro de 2026.

## Contexto

Muita gente também vai para o Google Cloud. Um terceiro lado executável seria bom, se houvesse um emulador que instala sem Docker e acrescenta evidência.

## Decisão

As tabelas de serviços e o simulador têm uma coluna do Google Cloud, conferida na documentação oficial. Nenhum adaptador é executado.

## Opções recusadas

| Opção | Por que não |
|---|---|
| O emulador de Pub/Sub do Google | Exige o Google Cloud CLI e um JDK, ou um contêiner |
| `gcp-storage-emulator` 2026.7.19, do PyPI | Instala com pip e é mantido. Em 26 de dezembro de 2026, aceitou um segundo upload com `if_generation_match=0`, que significa "só se não existir". Pela documentação, o serviço real recusa. O teste mais importante do laboratório 1 mostraria commits perdidos que não existem, ou nos obrigaria a enfraquecê-lo |
| Um adaptador sem nenhum teste | Uma afirmação sem evidência |

## Consequências

Duas nuvens são executadas e três são explicadas. As tabelas dizem qual é qual.

## Sinal de que é hora de mudar

Surge um emulador que só precisa de pip e respeita a precondição. Então o teste em `tests/test_adapters.py` ganha um quarto parâmetro.
