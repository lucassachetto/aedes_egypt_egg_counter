# Proposta de Treinamento: Contagem de Ovos com Deep Learning

## Referência

Este documento é baseado no artigo:

> **Vicente, M. N. O. et al.** (2025). *Aedes aegypti Egg Counting with Neural Networks for Object Detection*. Revista de Informática Teórica e Aplicada (RITA), Vol. 32, Num. 1, pp. 287-298.
> 
> DOI: [10.22456/2175-2745.143494](http://dx.doi.org/10.22456/2175-2745.143494)

---

## Objetivo

Implementar um sistema de contagem automática de ovos de *Aedes aegypti* utilizando redes neurais de detecção de objetos, baseado na metodologia do artigo de referência.

---

## Metodologia do Artigo

### Dataset Original

| Característica | Valor |
|----------------|-------|
| Total de imagens | 247 |
| Imagens de campo | 123 |
| Imagens de laboratório (F1) | 124 |
| Total de ovos anotados | 12.513 |
| Formato de anotação | COCO-JSON |
| Ferramenta de anotação | Roboflow |

### Arquiteturas Testadas

| Arquitetura | Backbone | MAE Mediano | Pearson's r |
|-------------|----------|-------------|-------------|
| Faster R-CNN | ResNet50-FPN | 8.958 | 0.963 |
| SABL | ResNet50-FPN | 11.146 | 0.958 |
| **FoveaBox** | ResNet50-FPN | **6.854** | **0.989** |

### Configuração de Treinamento (Artigo)

```
Framework: MMDetection
Otimizador: SGD (momentum=0.9, weight_decay=0.0001)
Learning Rate: 0.01 (FoveaBox/SABL), 0.02 (Faster R-CNN)
Epochs: 30
Validação: 10-fold cross validation
Tamanho de imagem: 1333 x 800
Max detecções: 1000
Pré-treinamento: COCO dataset
```

---

## Nossa Proposta

### Modelo Escolhido: YOLOv8

Optamos por **YOLOv8** ao invés de FoveaBox por:
- ✅ Melhor performance em tempo real
- ✅ Setup mais simples (Ultralytics)
- ✅ Boa integração com GPU NVIDIA
- ✅ Comunidade ativa e documentação extensa

### Dataset a Construir

**Meta inicial:** 150-200 imagens anotadas

| Categoria | Quantidade | Descrição |
|-----------|------------|-----------|
| Poucos ovos | 50 imagens | 1-30 ovos por imagem |
| Quantidade média | 50 imagens | 30-100 ovos |
| Alta densidade | 50 imagens | 100+ ovos, clusters |
| Casos difíceis | 30 imagens | Sujeira, borda, sobreposição |

### Configuração de Treinamento Proposta

```yaml
# Baseado no artigo, adaptado para YOLOv8
model: yolov8n.pt  # Nano para velocidade
epochs: 100
imgsz: 640
batch: 16
optimizer: SGD
lr0: 0.01
momentum: 0.9
weight_decay: 0.0001
```

---

## Pipeline de Implementação

```mermaid
flowchart LR
    A[Captura de Imagens] --> B[Anotação no Roboflow]
    B --> C[Treinamento YOLOv8]
    C --> D[Validação]
    D --> E[Integração no App]
    E --> F[Deploy]
```

### Fase 1: Coleta de Dados
- Adicionar botão "Capturar Foto" no aplicativo
- Salvar imagens com metadados (timestamp, parâmetros)
- Meta: 150-200 imagens variadas

### Fase 2: Anotação
- Upload para Roboflow
- Desenhar bounding boxes em cada ovo
- Exportar em formato YOLOv8

### Fase 3: Treinamento
- Treinar modelo YOLOv8n
- Validar métricas (mAP > 0.8)
- Exportar para ONNX/TensorRT

### Fase 4: Integração
- Substituir método clássico por YOLO
- Manter fallback para método OpenCV
- Otimizar para tempo real

---

## Métricas de Sucesso

Baseado no artigo, nossas metas são:

| Métrica | Meta | Artigo (FoveaBox) |
|---------|------|-------------------|
| MAE | < 10 | 6.854 |
| Pearson's r | > 0.95 | 0.989 |
| mAP50 | > 0.80 | - |
| FPS (RTX 4060) | > 30 | - |

---

## Referências Adicionais

1. **Brun, A. L. et al.** (2020). Uma revisão das técnicas computacionais para contagem de ovos de Aedes aegypti em imagens de ovitrampas. *Revista Brasileira de Computação Aplicada*, 12(3), 1-15.

2. **Garcia, P. S. C. et al.** (2019). Acquisition of digital images and identification of Aedes aegypti mosquito eggs using classification and deep learning. *IEEE*, 47-53.

3. **Kong, T. et al.** (2020). FoveaBox: Beyond anchor-based object detection. *IEEE Transactions on Image Processing*, 29, 7389-7398.

4. **Ultralytics.** (2023). YOLOv8 Documentation. https://docs.ultralytics.com/
