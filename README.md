# Egg Counter - Microscope POC

Sistema de contagem de ovos em microscópio usando visão computacional.

## Requisitos

- Python 3.8+
- Webcam/Microscópio conectado como câmera

## Instalação

```bash
pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

## Funcionalidades

- ✅ Seleção de câmera (suporta múltiplas câmeras)
- ✅ Visualização em tempo real
- ✅ Contagem automática de ovos
- ✅ Upload de imagem para testes
- ✅ Ajuste de parâmetros de detecção em tempo real

## Controles

- **Seleção de Câmera**: Dropdown no topo da interface
- **Threshold**: Ajusta o limiar de binarização (objetos mais escuros que este valor são detectados)
- **Área Mínima**: Tamanho mínimo do ovo (pixels²)
- **Área Máxima**: Tamanho máximo do ovo (pixels²)
- **Aspect Ratio Mín/Máx**: Proporção largura/altura (1.5-4.0 para grão de arroz)
- **Separar ovos grudados**: Ativa/desativa algoritmo Watershed
- **Salvar etapas de processamento**: Salva imagens de debug mostrando cada filtro aplicado
- **Upload Imagem**: Testa detecção em imagem estática

## 🔍 Debug de Filtros

Ao fazer upload de uma imagem com a opção **"Salvar etapas de processamento"** ativada, o sistema gera automaticamente 11 imagens na pasta `debug_images/` mostrando cada etapa:

1. `01_original.png` - Imagem original
2. `02_grayscale.png` - Conversão para cinza
3. `03_gaussian_blur.png` - Blur gaussiano aplicado
4. `04_threshold_inverted.png` - Threshold invertido (ovos pretos → brancos)
5. `05_morphology_opening.png` - Abertura (remove ruído)
6. `06_morphology_closing.png` - Fechamento (preenche buracos)
7. `07_distance_transform.png` - Transformada de distância (se Watershed ativo)
8. `08_watershed_sure_foreground.png` - Centros dos ovos (se Watershed ativo)
9. `09_watershed_unknown_region.png` - Regiões desconhecidas (se Watershed ativo)
10. `10_watershed_result.png` - Resultado do Watershed (se Watershed ativo)
11. `11_final_detection.png` - Resultado final com detecções

**Veja o arquivo [DEBUG_IMAGES_GUIDE.md](DEBUG_IMAGES_GUIDE.md) para guia completo de análise.**

## Algoritmo

O sistema usa detecção otimizada para ovos **pretos em formato de grão de arroz**:
1. Conversão para escala de cinza
2. Blur gaussiano para reduzir ruído
3. **Threshold invertido** (detecta objetos escuros/pretos)
4. Operações morfológicas (abertura + fechamento)
5. **Watershed** para separar ovos grudados (opcional)
6. Detecção de contornos
7. Ajuste de **elipses** aos contornos
8. Filtragem por área e **aspect ratio** (proporção largura/altura)
