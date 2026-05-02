# Compressão de Imagens PGM com Codificação Aritmética

## Visão geral
Este projeto implementa um pipeline completo de compressão e descompressão de imagens PGM (formato P2, texto) usando codificação aritmética. O fluxo inclui leitura de imagens, cálculo de resíduos (predição simples), modelagem estatística e codificação/decodificação aritmética, além da reconstrução da imagem e avaliação da taxa de compressão.

O objetivo principal é demonstrar os fundamentos de compressão sem perdas para imagens em tons de cinza, de forma didática e modular.

## Principais recursos
- Leitura e escrita de imagens PGM (ASCII/P2)
- Conversão de pixels em resíduos usando diferença módulo
- Codificação aritmética com precisão configurável
- Gravação de codestream binário com cabeçalho e tabela de frequências
- Reconstrução da imagem a partir do codestream
- Cálculo da taxa de compressão

## Como funciona
1. **Leitura da imagem PGM**: a imagem é carregada como uma lista linear de pixels.
2. **Cálculo de resíduos**: cada pixel vira o residuo da diferença em relação ao pixel anterior, módulo `maxval + 1`.
3. **Modelo estatístico**: é gerada a tabela de frequências e a distribuição cumulativa dos símbolos.
4. **Codificação aritmética**: os resíduos são codificados em um bitstream compacto.
5. **Codestream**: o bitstream é salvo em arquivo binário com cabeçalho e frequências.
6. **Decodificação e reconstrução**: o bitstream é decodificado para resíduos e a imagem original é reconstruída.

### Formato do codestream
O arquivo `.code` gravado em `codestreams/` possui:
- **MAGIC**: 4 bytes (`ARIT`)
- **bit_len**: 4 bytes (tamanho do bitstream)
- **symbol_count**: 2 bytes (quantidade de símbolos)
- **tabela de frequências**: pares `(símbolo, frequência)`
- **bitstream compactado**

## Estrutura do projeto
```
arithmetic.py        # Codificação/decodificação aritmética e modelo
pgm.py               # Leitura/escrita de PGM (P2)
utils.py             # Resíduos, codestream e funções utilitárias
main.py              # Pipeline completo para imagens de exemplo
imagens/             # Imagens de entrada PGM
codestreams/         # Saída dos codestreams
reconstruidas/       # Imagens reconstruídas
```

## Requisitos
- Python 3.8+ (recomendado 3.10+)
- Nenhuma dependência externa

## Como executar
O script principal processa as imagens de exemplo e gera os codestreams e as imagens reconstruídas:

```bash
python main.py
```

Saídas esperadas:
- Arquivos `.code` em `codestreams/`
- Imagens `.pgm` reconstruídas em `reconstruidas/`
- Taxa de compressão impressa no terminal

## Uso programático
Se quiser comprimir e descomprimir imagens manualmente, você pode usar as funções de `utils.py`:

```python
from utils import compress_image, decompress_image

# Compressão
length = compress_image("imagens/lena_ascii.pgm", "codestreams/lena_ascii.code")

# Descompressão (largura, altura e maxval devem ser conhecidos)
decompress_image(
	"codestreams/lena_ascii.code",
	"reconstruidas/lena_ascii-rec.pgm",
	width=512,
	height=512,
	maxval=255,
	length=length,
)
```

## Observações e limitações
- O formato PGM esperado é o ASCII (P2). Não há suporte a P5 (binário).
- A codificação usa busca linear na tabela de símbolos; isso é aceitável para até 256 símbolos.
- A taxa de compressão depende do conteúdo da imagem e do modelo simples de predição.

## Possíveis melhorias
- Implementar suporte a PGM binário (P5)
- Preditores mais sofisticados (e.g., vizinho superior/esquerdo)
- Otimização da decodificação (busca binária na distribuição cumulativa)
- Interface de linha de comando para compressão/descompressão genérica
