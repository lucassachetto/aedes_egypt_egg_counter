"""
Egg Counter - Microscope POC
Sistema de contagem de ovos em microscópio usando OpenCV
"""

import cv2
import numpy as np
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import threading
import os
from datetime import datetime


class EggCounterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Egg Counter - Microscope POC")
        self.root.geometry("1200x800")
        
        # Variáveis de controle
        self.camera_index = tk.IntVar(value=0)
        self.threshold_value = tk.IntVar(value=130)
        self.min_area = tk.IntVar(value=100)
        self.max_area = tk.IntVar(value=3000)
        self.min_aspect_ratio = tk.DoubleVar(value=1.5)
        self.max_aspect_ratio = tk.DoubleVar(value=4.0)
        self.use_watershed = tk.BooleanVar(value=False)
        self.is_running = False
        self.cap = None
        self.current_frame = None
        self.test_image = None
        self.save_debug_images = tk.BooleanVar(value=False)
        self.debug_folder = "debug_images"
        
        # Criar interface
        self.create_widgets()
        
        # Detectar câmeras disponíveis
        self.available_cameras = self.detect_cameras()
        self.update_camera_list()
        
    def detect_cameras(self):
        """Detecta todas as câmeras disponíveis"""
        cameras = []
        for i in range(10):  # Testa até 10 câmeras
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                cameras.append(i)
                cap.release()
        return cameras if cameras else [0]  # Retorna pelo menos câmera 0
    
    def create_widgets(self):
        """Cria a interface gráfica"""
        # Frame superior - Controles
        control_frame = ttk.Frame(self.root, padding="10")
        control_frame.pack(side=tk.TOP, fill=tk.X)
        
        # Seleção de câmera
        ttk.Label(control_frame, text="Câmera:").grid(row=0, column=0, padx=5)
        self.camera_combo = ttk.Combobox(control_frame, textvariable=self.camera_index, 
                                         state="readonly", width=15)
        self.camera_combo.grid(row=0, column=1, padx=5)
        self.camera_combo.bind("<<ComboboxSelected>>", self.change_camera)
        
        # Botões de controle
        self.start_button = ttk.Button(control_frame, text="Iniciar Câmera", 
                                       command=self.toggle_camera)
        self.start_button.grid(row=0, column=2, padx=5)
        
        ttk.Button(control_frame, text="Upload Imagem", 
                  command=self.upload_image).grid(row=0, column=3, padx=5)
        
        ttk.Button(control_frame, text="Limpar Imagem", 
                  command=self.clear_test_image).grid(row=0, column=4, padx=5)
        
        # Checkbox para salvar imagens de debug
        ttk.Checkbutton(control_frame, text="Salvar etapas de processamento", 
                       variable=self.save_debug_images).grid(row=0, column=5, padx=5)
        
        # Frame de parâmetros
        param_frame = ttk.LabelFrame(self.root, text="Parâmetros de Detecção (Ovos Pretos)", padding="10")
        param_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)
        
        # Threshold
        ttk.Label(param_frame, text="Threshold:").grid(row=0, column=0, padx=5, sticky=tk.W)
        ttk.Scale(param_frame, from_=0, to=255, variable=self.threshold_value, 
                 orient=tk.HORIZONTAL, length=200).grid(row=0, column=1, padx=5)
        self.threshold_label = ttk.Label(param_frame, text="100")
        self.threshold_label.grid(row=0, column=2, padx=5)
        self.threshold_value.trace_add("write", self.update_threshold_label)
        
        # Área mínima
        ttk.Label(param_frame, text="Área Mínima (px²):").grid(row=1, column=0, padx=5, sticky=tk.W)
        ttk.Scale(param_frame, from_=10, to=1000, variable=self.min_area, 
                 orient=tk.HORIZONTAL, length=200).grid(row=1, column=1, padx=5)
        self.min_area_label = ttk.Label(param_frame, text="100")
        self.min_area_label.grid(row=1, column=2, padx=5)
        self.min_area.trace_add("write", self.update_min_area_label)
        
        # Área máxima
        ttk.Label(param_frame, text="Área Máxima (px²):").grid(row=2, column=0, padx=5, sticky=tk.W)
        ttk.Scale(param_frame, from_=500, to=10000, variable=self.max_area, 
                 orient=tk.HORIZONTAL, length=200).grid(row=2, column=1, padx=5)
        self.max_area_label = ttk.Label(param_frame, text="3000")
        self.max_area_label.grid(row=2, column=2, padx=5)
        self.max_area.trace_add("write", self.update_max_area_label)
        
        # Aspect Ratio Mínimo (para formato de grão de arroz)
        ttk.Label(param_frame, text="Aspect Ratio Mín:").grid(row=3, column=0, padx=5, sticky=tk.W)
        ttk.Scale(param_frame, from_=1.0, to=5.0, variable=self.min_aspect_ratio, 
                 orient=tk.HORIZONTAL, length=200).grid(row=3, column=1, padx=5)
        self.min_aspect_label = ttk.Label(param_frame, text="1.5")
        self.min_aspect_label.grid(row=3, column=2, padx=5)
        self.min_aspect_ratio.trace_add("write", self.update_min_aspect_label)
        
        # Aspect Ratio Máximo
        ttk.Label(param_frame, text="Aspect Ratio Máx:").grid(row=4, column=0, padx=5, sticky=tk.W)
        ttk.Scale(param_frame, from_=2.0, to=8.0, variable=self.max_aspect_ratio, 
                 orient=tk.HORIZONTAL, length=200).grid(row=4, column=1, padx=5)
        self.max_aspect_label = ttk.Label(param_frame, text="4.0")
        self.max_aspect_label.grid(row=4, column=2, padx=5)
        self.max_aspect_ratio.trace_add("write", self.update_max_aspect_label)
        
        # Checkbox para Watershed (separar ovos grudados)
        ttk.Checkbutton(param_frame, text="Separar ovos grudados (Watershed)", 
                       variable=self.use_watershed).grid(row=5, column=0, columnspan=3, padx=5, pady=5, sticky=tk.W)
        
        # Frame principal - Vídeo
        video_frame = ttk.Frame(self.root)
        video_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Canvas para exibir vídeo
        self.canvas = tk.Canvas(video_frame, bg="black")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Frame inferior - Informações
        info_frame = ttk.Frame(self.root, padding="10")
        info_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Contador de ovos
        self.count_label = ttk.Label(info_frame, text="Ovos detectados: 0", 
                                     font=("Arial", 16, "bold"))
        self.count_label.pack(side=tk.LEFT, padx=10)
        
        # Status
        self.status_label = ttk.Label(info_frame, text="Status: Aguardando...", 
                                      font=("Arial", 10))
        self.status_label.pack(side=tk.RIGHT, padx=10)
    
    def update_threshold_label(self, *args):
        self.threshold_label.config(text=str(self.threshold_value.get()))
    
    def update_min_area_label(self, *args):
        self.min_area_label.config(text=str(self.min_area.get()))
    
    def update_max_area_label(self, *args):
        self.max_area_label.config(text=str(self.max_area.get()))
    
    def update_min_aspect_label(self, *args):
        self.min_aspect_label.config(text=f"{self.min_aspect_ratio.get():.1f}")
    
    def update_max_aspect_label(self, *args):
        self.max_aspect_label.config(text=f"{self.max_aspect_ratio.get():.1f}")
    
    def update_camera_list(self):
        """Atualiza a lista de câmeras disponíveis"""
        camera_list = [f"Câmera {i}" for i in self.available_cameras]
        self.camera_combo['values'] = camera_list
        if camera_list:
            self.camera_combo.current(0)
    
    def change_camera(self, event=None):
        """Troca a câmera ativa"""
        if self.is_running:
            self.stop_camera()
            self.start_camera()
    
    def toggle_camera(self):
        """Inicia ou para a câmera"""
        if self.is_running:
            self.stop_camera()
        else:
            self.start_camera()
    
    def start_camera(self):
        """Inicia a captura de vídeo"""
        camera_idx = self.available_cameras[self.camera_combo.current()]
        self.cap = cv2.VideoCapture(camera_idx)
        
        if not self.cap.isOpened():
            messagebox.showerror("Erro", f"Não foi possível abrir a câmera {camera_idx}")
            return
        
        self.is_running = True
        self.start_button.config(text="Parar Câmera")
        self.status_label.config(text="Status: Câmera ativa")
        self.test_image = None  # Limpa imagem de teste ao iniciar câmera
        
        # Inicia thread de captura
        self.video_thread = threading.Thread(target=self.update_frame, daemon=True)
        self.video_thread.start()
    
    def stop_camera(self):
        """Para a captura de vídeo"""
        self.is_running = False
        if self.cap:
            self.cap.release()
        self.start_button.config(text="Iniciar Câmera")
        self.status_label.config(text="Status: Câmera parada")
    
    def upload_image(self):
        """Faz upload de uma imagem para teste"""
        file_path = filedialog.askopenfilename(
            title="Selecione uma imagem",
            filetypes=[("Imagens", "*.png *.jpg *.jpeg *.bmp *.tiff"), ("Todos", "*.*")]
        )
        
        if file_path:
            # Para a câmera se estiver rodando
            if self.is_running:
                self.stop_camera()
            
            # Carrega a imagem
            self.test_image = cv2.imread(file_path)
            if self.test_image is None:
                messagebox.showerror("Erro", "Não foi possível carregar a imagem")
                return
            
            self.status_label.config(text=f"Status: Imagem carregada - {file_path.split('/')[-1]}")
            self.process_test_image()
    
    def clear_test_image(self):
        """Limpa a imagem de teste"""
        self.test_image = None
        self.canvas.delete("all")
        self.count_label.config(text="Ovos detectados: 0")
        self.status_label.config(text="Status: Imagem limpa")
    
    def process_test_image(self):
        """Processa a imagem de teste"""
        if self.test_image is None:
            return
        
        # Processa a imagem (com salvamento de debug se ativado)
        processed, count = self.detect_eggs(self.test_image.copy(), save_steps=self.save_debug_images.get())
        
        # Atualiza contador
        self.count_label.config(text=f"Ovos detectados: {count}")
        
        # Exibe a imagem
        self.display_image(processed)
        
        # Notifica usuário se salvou imagens
        if self.save_debug_images.get():
            messagebox.showinfo("Debug", f"Etapas de processamento salvas em: {os.path.abspath(self.debug_folder)}")
    
    def update_frame(self):
        """Atualiza o frame da câmera continuamente"""
        while self.is_running:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            # Processa o frame
            processed, count = self.detect_eggs(frame)
            
            # Atualiza contador
            self.count_label.config(text=f"Ovos detectados: {count}")
            
            # Exibe o frame
            self.display_image(processed)
    
    def detect_eggs(self, frame, save_steps=False):
        """
        Detecta ovos pretos em formato de grão de arroz usando threshold invertido,
        detecção de elipses e watershed para separar ovos grudados.
        
        Args:
            frame: Imagem de entrada
            save_steps: Se True, salva cada etapa de processamento como imagem
        
        Retorna: (frame processado, contagem de ovos)
        """
        # Cria pasta de debug se necessário
        if save_steps:
            os.makedirs(self.debug_folder, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Salva imagem original
            cv2.imwrite(os.path.join(self.debug_folder, f"{timestamp}_01_original.png"), frame)
        # Converte para escala de cinza
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        if save_steps:
            cv2.imwrite(os.path.join(self.debug_folder, f"{timestamp}_02_grayscale.png"), gray)
        
        # Novo step: Converte pixels > 55 para branco (255)
        # Isso ajuda a isolar objetos escuros (ovos) do fundo
        brightness_filtered = gray.copy()
        brightness_filtered[brightness_filtered > 55] = 255
        if save_steps:
            cv2.imwrite(os.path.join(self.debug_folder, f"{timestamp}_03_brightness_filter.png"), brightness_filtered)
        
        # Aplica blur gaussiano para reduzir ruído
        blurred = cv2.GaussianBlur(brightness_filtered, (5, 5), 0)
        if save_steps:
            cv2.imwrite(os.path.join(self.debug_folder, f"{timestamp}_04_gaussian_blur.png"), blurred)
            
            # Salva matriz de pixels (reduzida) e análise estatística
            self.save_matrix_analysis(blurred, timestamp)
        
        # Threshold INVERTIDO para detectar objetos PRETOS (escuros)
        # Pixels mais escuros que o threshold ficam brancos (255)
        _, thresh = cv2.threshold(blurred, self.threshold_value.get(), 255, cv2.THRESH_BINARY_INV)
        if save_steps:
            cv2.imwrite(os.path.join(self.debug_folder, f"{timestamp}_05_threshold_inverted.png"), thresh)
        
        # Operações morfológicas para limpar ruído
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        thresh_opened = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=2)
        if save_steps:
            cv2.imwrite(os.path.join(self.debug_folder, f"{timestamp}_06_morphology_opening.png"), thresh_opened)
        
        thresh = cv2.morphologyEx(thresh_opened, cv2.MORPH_CLOSE, kernel, iterations=2)
        if save_steps:
            cv2.imwrite(os.path.join(self.debug_folder, f"{timestamp}_07_morphology_closing.png"), thresh)
        
        # Se watershed está ativado, tenta separar ovos grudados
        watershed_markers = None
        if self.use_watershed.get():
            thresh_before_watershed = thresh.copy()
            thresh, watershed_markers = self.apply_watershed(thresh, save_steps, timestamp if save_steps else None)
            if save_steps:
                cv2.imwrite(os.path.join(self.debug_folder, f"{timestamp}_11_watershed_result.png"), thresh)
        
        # Encontra contornos
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Filtra e conta ovos - ABORDAGEM HÍBRIDA
        egg_count = 0
        min_area = self.min_area.get()
        max_area = self.max_area.get()
        min_aspect = self.min_aspect_ratio.get()
        max_aspect = self.max_aspect_ratio.get()
        
        # Calcula área média de um ovo (para estimativa em aglomerados)
        avg_egg_area = (min_area + max_area) / 2
        
        for contour in contours:
            area = cv2.contourArea(contour)
            
            # Ignora contornos muito pequenos
            if area < min_area:
                continue
            
            # CASO 1: Contorno pequeno/médio - tenta ajustar elipse (ovo individual)
            if area <= max_area * 1.5 and len(contour) >= 5:
                try:
                    ellipse = cv2.fitEllipse(contour)
                    (center, axes, angle) = ellipse
                    
                    # Calcula aspect ratio
                    major_axis = max(axes)
                    minor_axis = min(axes)
                    
                    if minor_axis > 0:
                        aspect_ratio = major_axis / minor_axis
                        
                        # Filtra por aspect ratio (formato de grão de arroz)
                        if min_aspect <= aspect_ratio <= max_aspect:
                            egg_count += 1
                            
                            # Desenha elipse verde
                            cv2.ellipse(frame, ellipse, (0, 255, 0), 2)
                            
                            # Desenha centro vermelho
                            cx, cy = int(center[0]), int(center[1])
                            cv2.circle(frame, (cx, cy), 5, (0, 0, 255), -1)
                            
                            # Adiciona texto com aspect ratio
                            cv2.putText(frame, f"{aspect_ratio:.1f}", 
                                      (cx + 10, cy - 10), 
                                      cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)
                except:
                    # Se não conseguir ajustar elipse, tenta estimar por área
                    if area >= min_area:
                        estimated_eggs = max(1, int(round(area / avg_egg_area)))
                        egg_count += estimated_eggs
                        
                        # Desenha contorno laranja (estimativa)
                        cv2.drawContours(frame, [contour], -1, (0, 165, 255), 2)
                        
                        # Marca centro
                        M = cv2.moments(contour)
                        if M["m00"] != 0:
                            cx = int(M["m10"] / M["m00"])
                            cy = int(M["m01"] / M["m00"])
                            cv2.circle(frame, (cx, cy), 5, (0, 165, 255), -1)
                            cv2.putText(frame, f"~{estimated_eggs}", 
                                      (cx + 10, cy - 10), 
                                      cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 165, 255), 1)
            
            # CASO 2: Contorno grande - aglomerado de ovos
            # Usa markers do watershed para contar ovos individuais
            else:
                if watershed_markers is not None:
                    # Cria máscara para este contorno
                    mask = np.zeros(thresh.shape, dtype=np.uint8)
                    cv2.drawContours(mask, [contour], -1, 255, -1)
                    
                    # Conta quantos markers únicos existem nesta região
                    unique_markers = np.unique(watershed_markers[mask == 255])
                    # Remove background (0) e border (-1)
                    unique_markers = unique_markers[(unique_markers > 0)]
                    num_eggs_in_cluster = len(unique_markers)
                    
                    if num_eggs_in_cluster > 0:
                        egg_count += num_eggs_in_cluster
                        
                        # Desenha contorno azul (aglomerado)
                        cv2.drawContours(frame, [contour], -1, (255, 0, 0), 2)
                        
                        # Marca centro
                        M = cv2.moments(contour)
                        if M["m00"] != 0:
                            cx = int(M["m10"] / M["m00"])
                            cy = int(M["m01"] / M["m00"])
                            cv2.circle(frame, (cx, cy), 7, (255, 0, 0), -1)
                            cv2.putText(frame, f"Cluster: {num_eggs_in_cluster}", 
                                      (cx + 10, cy - 10), 
                                      cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)
                else:
                    # Fallback: estima por área
                    estimated_eggs = max(1, int(round(area / avg_egg_area)))
                    egg_count += estimated_eggs
                    
                    # Desenha contorno laranja
                    cv2.drawContours(frame, [contour], -1, (0, 165, 255), 2)
                    
                    M = cv2.moments(contour)
                    if M["m00"] != 0:
                        cx = int(M["m10"] / M["m00"])
                        cy = int(M["m01"] / M["m00"])
                        cv2.circle(frame, (cx, cy), 5, (0, 165, 255), -1)
                        cv2.putText(frame, f"~{estimated_eggs}", 
                                  (cx + 10, cy - 10), 
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 165, 255), 1)
        
        # Salva resultado final com detecções
        if save_steps:
            # Adiciona texto com contagem total
            result_frame = frame.copy()
            cv2.putText(result_frame, f"Total: {egg_count} ovos", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.imwrite(os.path.join(self.debug_folder, f"{timestamp}_12_final_detection.png"), result_frame)
        
        return frame, egg_count
    
    def apply_watershed(self, thresh, save_steps=False, timestamp=None):
        """
        Aplica o algoritmo Watershed para separar ovos grudados
        
        Args:
            thresh: Imagem binarizada
            save_steps: Se True, salva etapas intermediárias
            timestamp: Timestamp para nomear arquivos
            
        Returns:
            result: Imagem binária segmentada
            markers: Markers do watershed (para contagem de ovos em aglomerados)
        """
        # Distance transform
        dist_transform = cv2.distanceTransform(thresh, cv2.DIST_L2, 5)
        if save_steps and timestamp:
            # Normaliza para visualização (0-255)
            dist_normalized = cv2.normalize(dist_transform, None, 0, 255, cv2.NORM_MINMAX, dtype=cv2.CV_8U)
            cv2.imwrite(os.path.join(self.debug_folder, f"{timestamp}_08_distance_transform.png"), dist_normalized)
        
        # Threshold na distance transform para encontrar regiões "seguras" (centros dos ovos)
        _, sure_fg = cv2.threshold(dist_transform, 0.3 * dist_transform.max(), 255, 0)
        sure_fg = np.uint8(sure_fg)
        if save_steps and timestamp:
            cv2.imwrite(os.path.join(self.debug_folder, f"{timestamp}_09_watershed_sure_foreground.png"), sure_fg)
        
        # Encontra regiões desconhecidas
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        sure_bg = cv2.dilate(thresh, kernel, iterations=3)
        unknown = cv2.subtract(sure_bg, sure_fg)
        if save_steps and timestamp:
            cv2.imwrite(os.path.join(self.debug_folder, f"{timestamp}_10_watershed_unknown_region.png"), unknown)
        
        # Marca componentes conectados
        _, markers = cv2.connectedComponents(sure_fg)
        markers = markers + 1
        markers[unknown == 255] = 0
        
        # Aplica watershed (precisa de imagem colorida)
        temp_color = cv2.cvtColor(thresh, cv2.COLOR_GRAY2BGR)
        markers_watershed = cv2.watershed(temp_color, markers.copy())
        
        # Cria nova imagem binária com ovos separados
        result = np.zeros_like(thresh)
        result[markers_watershed > 1] = 255
        
        return result, markers_watershed
    
    def save_matrix_analysis(self, blurred, timestamp):
        """
        Salva análise da matriz de pixels após Gaussian Blur
        Inclui: matriz reduzida, histograma, estatísticas e sugestão de threshold
        """
        h, w = blurred.shape
        
        # 1. MATRIZ REDUZIDA (downsampled para facilitar visualização)
        # Reduz para aproximadamente 50x50 pixels
        scale_factor = max(h, w) // 50
        if scale_factor < 1:
            scale_factor = 1
        
        downsampled = blurred[::scale_factor, ::scale_factor]
        
        # Salva matriz em arquivo texto
        matrix_file = os.path.join(self.debug_folder, f"{timestamp}_04_matrix.txt")
        with open(matrix_file, 'w') as f:
            f.write("=" * 80 + "\n")
            f.write("MATRIZ DE PIXELS APÓS GAUSSIAN BLUR (Reduzida)\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"Tamanho original: {h}x{w} pixels\n")
            f.write(f"Tamanho reduzido: {downsampled.shape[0]}x{downsampled.shape[1]} pixels\n")
            f.write(f"Fator de redução: {scale_factor}x\n")
            f.write(f"Valores: 0 (preto) a 255 (branco)\n\n")
            f.write("LEGENDA:\n")
            f.write("  0-50   = Muito escuro (ovos pretos)\n")
            f.write("  51-100 = Escuro\n")
            f.write("  101-150 = Médio\n")
            f.write("  151-200 = Claro\n")
            f.write("  201-255 = Muito claro (fundo)\n\n")
            f.write("-" * 80 + "\n")
            f.write("MATRIZ:\n")
            f.write("-" * 80 + "\n\n")
            
            # Escreve matriz formatada
            for i, row in enumerate(downsampled):
                f.write(f"Linha {i:3d}: ")
                for val in row:
                    f.write(f"{val:3d} ")
                f.write("\n")
        
        # 2. ESTATÍSTICAS
        stats_file = os.path.join(self.debug_folder, f"{timestamp}_04_statistics.txt")
        with open(stats_file, 'w') as f:
            f.write("=" * 80 + "\n")
            f.write("ANÁLISE ESTATÍSTICA DA IMAGEM (Após Gaussian Blur)\n")
            f.write("=" * 80 + "\n\n")
            
            # Estatísticas básicas
            f.write("ESTATÍSTICAS GERAIS:\n")
            f.write("-" * 80 + "\n")
            f.write(f"Valor mínimo:    {np.min(blurred):3d} (pixel mais escuro)\n")
            f.write(f"Valor máximo:    {np.max(blurred):3d} (pixel mais claro)\n")
            f.write(f"Média:           {np.mean(blurred):6.2f}\n")
            f.write(f"Mediana:         {np.median(blurred):6.2f}\n")
            f.write(f"Desvio padrão:   {np.std(blurred):6.2f}\n\n")
            
            # Percentis
            f.write("PERCENTIS:\n")
            f.write("-" * 80 + "\n")
            percentiles = [5, 10, 25, 50, 75, 90, 95]
            for p in percentiles:
                val = np.percentile(blurred, p)
                f.write(f"  {p:2d}% dos pixels têm valor <= {val:6.2f}\n")
            f.write("\n")
            
            # Distribuição por faixas
            f.write("DISTRIBUIÇÃO POR FAIXAS:\n")
            f.write("-" * 80 + "\n")
            ranges = [
                (0, 50, "Muito escuro (ovos pretos)"),
                (51, 100, "Escuro"),
                (101, 150, "Médio"),
                (151, 200, "Claro"),
                (201, 255, "Muito claro (fundo)")
            ]
            
            total_pixels = blurred.size
            for min_val, max_val, label in ranges:
                count = np.sum((blurred >= min_val) & (blurred <= max_val))
                percentage = (count / total_pixels) * 100
                f.write(f"  {min_val:3d}-{max_val:3d} ({label:25s}): {count:8d} pixels ({percentage:5.2f}%)\n")
            f.write("\n")
            
            # Sugestão de threshold
            f.write("SUGESTÃO DE THRESHOLD:\n")
            f.write("-" * 80 + "\n")
            f.write("Para threshold invertido (detectar objetos PRETOS):\n\n")
            
            # Método 1: Entre percentil 25 e 75
            p25 = np.percentile(blurred, 25)
            p75 = np.percentile(blurred, 75)
            suggested_1 = (p25 + p75) / 2
            f.write(f"  Método 1 (Média entre P25 e P75): {suggested_1:.0f}\n")
            
            # Método 2: Otsu (se disponível)
            try:
                otsu_thresh, _ = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                f.write(f"  Método 2 (Otsu automático):       {otsu_thresh:.0f}\n")
            except:
                pass
            
            # Método 3: Baseado na média
            mean_val = np.mean(blurred)
            suggested_3 = mean_val * 0.8  # 80% da média
            f.write(f"  Método 3 (80% da média):           {suggested_3:.0f}\n\n")
            
            f.write("INTERPRETAÇÃO:\n")
            f.write("-" * 80 + "\n")
            f.write("- Valores MENORES que o threshold detectados como ovos (ficam brancos)\n")
            f.write("- Valores MAIORES que o threshold considerados fundo (ficam pretos)\n\n")
            f.write("RECOMENDAÇÃO:\n")
            f.write("-" * 80 + "\n")
            f.write(f"  Comece testando threshold = {suggested_1:.0f}\n")
            f.write(f"  Se detectar muito ruído: DIMINUA o threshold\n")
            f.write(f"  Se não detectar ovos: AUMENTE o threshold\n\n")
        
        # 3. HISTOGRAMA (imagem visual)
        import matplotlib
        matplotlib.use('Agg')  # Backend sem interface gráfica
        import matplotlib.pyplot as plt
        
        plt.figure(figsize=(12, 8))
        
        # Subplot 1: Histograma
        plt.subplot(2, 1, 1)
        hist, bins = np.histogram(blurred.flatten(), bins=256, range=(0, 256))
        plt.bar(bins[:-1], hist, width=1, color='gray', edgecolor='black', linewidth=0.5)
        plt.xlabel('Valor do Pixel (0=Preto, 255=Branco)', fontsize=12)
        plt.ylabel('Frequência (número de pixels)', fontsize=12)
        plt.title('Histograma de Valores de Pixels (Após Gaussian Blur)', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        
        # Marca threshold atual
        current_thresh = self.threshold_value.get()
        plt.axvline(x=current_thresh, color='red', linestyle='--', linewidth=2, label=f'Threshold atual: {current_thresh}')
        
        # Marca sugestão
        plt.axvline(x=suggested_1, color='green', linestyle='--', linewidth=2, label=f'Threshold sugerido: {suggested_1:.0f}')
        
        plt.legend(fontsize=10)
        
        # Subplot 2: Histograma cumulativo
        plt.subplot(2, 1, 2)
        cumulative = np.cumsum(hist)
        cumulative_pct = (cumulative / total_pixels) * 100
        plt.plot(bins[:-1], cumulative_pct, color='blue', linewidth=2)
        plt.xlabel('Valor do Pixel (0=Preto, 255=Branco)', fontsize=12)
        plt.ylabel('Percentual Acumulado (%)', fontsize=12)
        plt.title('Distribuição Cumulativa', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        
        # Marca threshold atual
        plt.axvline(x=current_thresh, color='red', linestyle='--', linewidth=2, label=f'Threshold atual: {current_thresh}')
        plt.axvline(x=suggested_1, color='green', linestyle='--', linewidth=2, label=f'Threshold sugerido: {suggested_1:.0f}')
        
        # Marca percentis importantes
        plt.axhline(y=25, color='orange', linestyle=':', alpha=0.5, label='P25')
        plt.axhline(y=75, color='orange', linestyle=':', alpha=0.5, label='P75')
        
        plt.legend(fontsize=10)
        plt.tight_layout()
        
        # Salva histograma
        histogram_file = os.path.join(self.debug_folder, f"{timestamp}_04_histogram.png")
        plt.savefig(histogram_file, dpi=150, bbox_inches='tight')
        plt.close()
    
    def display_image(self, frame):
        """Exibe a imagem no canvas"""
        # Redimensiona para caber no canvas
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        if canvas_width <= 1 or canvas_height <= 1:
            return
        
        # Calcula proporção
        h, w = frame.shape[:2]
        aspect = w / h
        
        if canvas_width / canvas_height > aspect:
            new_height = canvas_height
            new_width = int(new_height * aspect)
        else:
            new_width = canvas_width
            new_height = int(new_width / aspect)
        
        # Redimensiona
        resized = cv2.resize(frame, (new_width, new_height))
        
        # Converte BGR para RGB
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        
        # Converte para ImageTk
        img = Image.fromarray(rgb)
        imgtk = ImageTk.PhotoImage(image=img)
        
        # Atualiza canvas
        self.canvas.delete("all")
        self.canvas.create_image(canvas_width // 2, canvas_height // 2, 
                                image=imgtk, anchor=tk.CENTER)
        self.canvas.imgtk = imgtk  # Mantém referência
    
    def on_closing(self):
        """Cleanup ao fechar a aplicação"""
        self.is_running = False
        if self.cap:
            self.cap.release()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = EggCounterApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()
