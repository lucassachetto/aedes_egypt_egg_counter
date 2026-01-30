"""
Script para criar executável (.exe) do Egg Counter
Usa PyInstaller para empacotar a aplicação Python em um único arquivo executável
"""

import subprocess
import sys
import os
import shutil

def check_pyinstaller():
    """Verifica se PyInstaller está instalado"""
    try:
        import PyInstaller
        print("✓ PyInstaller já está instalado")
        return True
    except ImportError:
        print("✗ PyInstaller não encontrado")
        return False

def install_pyinstaller():
    """Instala PyInstaller"""
    print("\n📦 Instalando PyInstaller...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✓ PyInstaller instalado com sucesso!")
        return True
    except subprocess.CalledProcessError:
        print("✗ Erro ao instalar PyInstaller")
        return False

def clean_build_folders():
    """Remove pastas de build anteriores"""
    folders_to_clean = ['build', 'dist', '__pycache__']
    for folder in folders_to_clean:
        if os.path.exists(folder):
            print(f"🧹 Removendo pasta {folder}...")
            shutil.rmtree(folder)
    
    # Remove arquivos .spec antigos
    spec_files = [f for f in os.listdir('.') if f.endswith('.spec')]
    for spec_file in spec_files:
        print(f"🧹 Removendo {spec_file}...")
        os.remove(spec_file)

def build_executable():
    """Cria o executável usando PyInstaller"""
    print("\n🔨 Criando executável...")
    print("Isso pode levar alguns minutos...\n")
    
    # Comando PyInstaller com opções otimizadas
    cmd = [
        sys.executable,
        "-m", "PyInstaller",
        "--name=EggCounter",           # Nome do executável
        "--onefile",                    # Cria um único arquivo .exe
        "--windowed",                   # Sem console (apenas GUI)
        "--icon=NONE",                  # Sem ícone customizado (pode adicionar depois)
        "--add-data=README.md;.",       # Inclui README
        "--hidden-import=PIL._tkinter_finder",  # Import oculto necessário
        "--collect-all=cv2",            # Inclui todos os arquivos do OpenCV
        "--collect-all=numpy",          # Inclui todos os arquivos do NumPy
        "--noconfirm",                  # Sobrescreve sem perguntar
        "main.py"
    ]
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(result.stdout)
        print("\n✓ Executável criado com sucesso!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n✗ Erro ao criar executável:")
        print(e.stderr)
        return False

def create_distribution_folder():
    """Cria pasta de distribuição com o executável e arquivos necessários"""
    dist_folder = "EggCounter_Distribuicao"
    
    if os.path.exists(dist_folder):
        shutil.rmtree(dist_folder)
    
    os.makedirs(dist_folder)
    
    print(f"\n📁 Criando pasta de distribuição: {dist_folder}")
    
    # Copia executável
    exe_source = os.path.join("dist", "EggCounter.exe")
    if os.path.exists(exe_source):
        shutil.copy2(exe_source, dist_folder)
        print(f"  ✓ Copiado: EggCounter.exe")
    
    # Copia documentação
    docs = ["README.md"]
    for doc in docs:
        if os.path.exists(doc):
            shutil.copy2(doc, dist_folder)
            print(f"  ✓ Copiado: {doc}")
    
    # Cria pasta para debug_images
    debug_folder = os.path.join(dist_folder, "debug_images")
    os.makedirs(debug_folder, exist_ok=True)
    print(f"  ✓ Criada pasta: debug_images")
    
    # Cria arquivo LEIA-ME.txt
    readme_content = """
╔══════════════════════════════════════════════════════════════╗
║              EGG COUNTER - MICROSCOPE POC                    ║
║              Sistema de Contagem de Ovos                     ║
╚══════════════════════════════════════════════════════════════╝

📋 COMO USAR:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Execute o arquivo: EggCounter.exe

2. A aplicação abrirá automaticamente (pode demorar alguns segundos
   na primeira execução)

3. Você pode:
   • Usar uma câmera conectada ao computador
   • Fazer upload de uma imagem para análise

4. Ajuste os parâmetros de detecção conforme necessário


⚙️ REQUISITOS DO SISTEMA:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

• Windows 10 ou superior (64-bit)
• Mínimo 4GB de RAM
• Câmera USB (opcional, apenas se for usar captura ao vivo)


📁 ARQUIVOS INCLUÍDOS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

• EggCounter.exe          - Aplicação principal
• README.md               - Documentação completa
• GUIA_RAPIDO.txt        - Guia rápido de uso
• DEBUG_IMAGES_GUIDE.md  - Guia de debug
• debug_images/          - Pasta para imagens de debug


🐛 SOLUÇÃO DE PROBLEMAS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

• Se o Windows Defender bloquear: Clique em "Mais informações" 
  e depois "Executar assim mesmo"

• Se a câmera não funcionar: Verifique se está conectada e 
  autorizada nas configurações do Windows

• Para mais ajuda, consulte os arquivos de documentação


📧 SUPORTE:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Para reportar problemas ou sugestões, consulte o README.md

"""
    
    with open(os.path.join(dist_folder, "LEIA-ME.txt"), "w", encoding="utf-8") as f:
        f.write(readme_content)
    print(f"  ✓ Criado: LEIA-ME.txt")
    
    print(f"\n✓ Pasta de distribuição criada com sucesso!")
    print(f"\n📦 Localização: {os.path.abspath(dist_folder)}")
    
    # Calcula tamanho do executável
    exe_path = os.path.join(dist_folder, "EggCounter.exe")
    if os.path.exists(exe_path):
        size_mb = os.path.getsize(exe_path) / (1024 * 1024)
        print(f"📊 Tamanho do executável: {size_mb:.1f} MB")

def main():
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║        EGG COUNTER - BUILD EXECUTÁVEL (.EXE)                 ║")
    print("╚══════════════════════════════════════════════════════════════╝\n")
    
    # Verifica/instala PyInstaller
    if not check_pyinstaller():
        response = input("\nDeseja instalar PyInstaller agora? (s/n): ")
        if response.lower() != 's':
            print("❌ Build cancelado. PyInstaller é necessário.")
            return
        
        if not install_pyinstaller():
            print("❌ Não foi possível instalar PyInstaller.")
            return
    
    # Limpa builds anteriores
    print("\n🧹 Limpando builds anteriores...")
    clean_build_folders()
    
    # Cria executável
    if not build_executable():
        print("\n❌ Falha ao criar executável.")
        return
    
    # Cria pasta de distribuição
    create_distribution_folder()
    
    print("\n" + "="*60)
    print("✅ BUILD CONCLUÍDO COM SUCESSO!")
    print("="*60)
    print("\n📦 O executável está pronto para distribuição!")
    print("📁 Pasta: EggCounter_Distribuicao\\")
    print("\n💡 PRÓXIMOS PASSOS:")
    print("   1. Teste o executável em sua máquina")
    print("   2. Copie a pasta 'EggCounter_Distribuicao' para outras máquinas")
    print("   3. Execute EggCounter.exe (não precisa de Python instalado!)")
    print("\n⚠️  IMPORTANTE:")
    print("   • O executável pode demorar alguns segundos para abrir")
    print("   • Windows Defender pode pedir confirmação na primeira execução")
    print("   • Certifique-se de que a câmera está conectada (se for usar)")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Build cancelado pelo usuário.")
    except Exception as e:
        print(f"\n\n❌ Erro inesperado: {e}")
        import traceback
        traceback.print_exc()
