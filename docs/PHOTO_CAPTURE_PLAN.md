# Plano: Funcionalidade de Captura de Fotos

## Objetivo

Adicionar ao programa principal (`main.py`) a capacidade de capturar e salvar fotos do microscópio para posterior anotação e treinamento do modelo de deep learning.

---

## Funcionalidades a Implementar

### 1. Botão "Capturar Foto"
- Localização: Frame de controles superior
- Atalho de teclado: `Espaço` ou `C`
- Feedback visual ao capturar (flash ou borda)

### 2. Salvamento de Imagens
- Pasta destino: `dataset/images/`
- Formato: PNG (melhor qualidade para anotação)
- Nome: `egg_capture_YYYYMMDD_HHMMSS.png`

### 3. Metadados (CSV)
Salvar junto com a imagem:
- Timestamp
- Parâmetros atuais (threshold, área, etc.)
- Contagem estimada pelo método atual
- Fonte (câmera ou upload)

### 4. Contador de Sessão
- Mostrar quantas fotos foram capturadas na sessão
- Resetar ao fechar aplicação

---

## Modificações em `main.py`

### Novas Variáveis
```python
self.capture_folder = "dataset/images"
self.metadata_file = "dataset/metadata.csv"
self.session_captures = 0
```

### Novos Widgets
```python
# Botão Capturar
ttk.Button(control_frame, text="📷 Capturar Foto", 
          command=self.capture_photo).grid(row=0, column=6, padx=5)

# Label contador
self.capture_count_label = ttk.Label(control_frame, text="Capturas: 0")
self.capture_count_label.grid(row=0, column=7, padx=5)
```

### Novo Método
```python
def capture_photo(self):
    """Captura e salva foto atual para dataset de treinamento"""
    if self.current_frame is None:
        messagebox.showwarning("Aviso", "Nenhuma imagem para capturar")
        return
    
    # Criar pasta se não existir
    os.makedirs(self.capture_folder, exist_ok=True)
    
    # Gerar nome do arquivo
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"egg_capture_{timestamp}.png"
    filepath = os.path.join(self.capture_folder, filename)
    
    # Salvar imagem original (sem anotações)
    cv2.imwrite(filepath, self.current_frame)
    
    # Salvar metadados
    self._save_metadata(filename, timestamp)
    
    # Atualizar contador
    self.session_captures += 1
    self.capture_count_label.config(text=f"Capturas: {self.session_captures}")
    
    # Feedback visual
    self._flash_feedback()
    
    self.status_label.config(text=f"Foto salva: {filename}")
    
def _save_metadata(self, filename, timestamp):
    """Salva metadados da captura em CSV"""
    import csv
    
    metadata = {
        'filename': filename,
        'timestamp': timestamp,
        'threshold': self.threshold_value.get(),
        'min_area': self.min_area.get(),
        'max_area': self.max_area.get(),
        'min_aspect': self.min_aspect_ratio.get(),
        'max_aspect': self.max_aspect_ratio.get(),
        'watershed': self.use_watershed.get(),
        'estimated_count': self.current_count  # contagem atual
    }
    
    file_exists = os.path.exists(self.metadata_file)
    with open(self.metadata_file, 'a', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=metadata.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(metadata)

def _flash_feedback(self):
    """Feedback visual de captura"""
    original_bg = self.canvas.cget('bg')
    self.canvas.config(bg='white')
    self.root.after(100, lambda: self.canvas.config(bg=original_bg))
```

### Binding de Teclado
```python
# No __init__ ou create_widgets
self.root.bind('<space>', lambda e: self.capture_photo())
self.root.bind('c', lambda e: self.capture_photo())
self.root.bind('C', lambda e: self.capture_photo())
```

### Variável para Frame Atual
```python
# No update_frame, salvar referência ao frame original
self.current_frame = frame.copy()
self.current_count = count
```

---

## Estrutura de Arquivos Resultante

```
dataset/
├── images/
│   ├── egg_capture_20260130_103000.png
│   ├── egg_capture_20260130_103015.png
│   └── ...
└── metadata.csv
```

### Formato do `metadata.csv`
```csv
filename,timestamp,threshold,min_area,max_area,min_aspect,max_aspect,watershed,estimated_count
egg_capture_20260130_103000.png,20260130_103000,130,100,3000,1.5,4.0,False,42
egg_capture_20260130_103015.png,20260130_103015,130,100,3000,1.5,4.0,True,38
```

---

## Fluxo de Uso

```mermaid
flowchart TD
    A[Iniciar Aplicação] --> B[Conectar Câmera/Upload]
    B --> C{Imagem Adequada?}
    C -->|Não| D[Ajustar Posição/Foco]
    D --> C
    C -->|Sim| E[Pressionar ESPAÇO ou Clicar Capturar]
    E --> F[Foto Salva em dataset/images/]
    F --> G{Mais Fotos?}
    G -->|Sim| B
    G -->|Não| H[Upload para Roboflow]
```

---

## Próximos Passos

1. [ ] Implementar modificações em `main.py`
2. [ ] Testar captura com câmera
3. [ ] Testar captura com imagem upload
4. [ ] Capturar 150-200 imagens variadas
5. [ ] Upload para Roboflow para anotação
