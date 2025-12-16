"""
Script de verificación del proyecto.
Verifica que todos los componentes están en su lugar.

Autor: Grupo 4 - GE703 UNI
"""

import os
from pathlib import Path

def verificar_proyecto():
    """Verificar que todos los archivos y carpetas existen"""
    
    print("="*70)
    print("VERIFICACIÓN DEL PROYECTO")
    print("Predicción de Fallas Críticas - Shougang Hierro Perú")
    print("="*70 + "\n")
    
    raiz = Path(".")
    errores = []
    advertencias = []
    
    # Archivos de documentación
    print("📄 Verificando documentación...")
    docs = [
        "INDICE.md",
        "INICIO_RAPIDO.md",
        "RESUMEN_EJECUTIVO.md",
        "PROYECTO_ESTRUCTURA.md",
        "DIAGRAMA_VISUAL.md",
        "INSTRUCCIONES.md",
        "ENTREGABLES.md",
        "readme.md",
        "requirements.txt",
        ".gitignore"
    ]
    
    for doc in docs:
        if (raiz / doc).exists():
            print(f"  ✅ {doc}")
        else:
            print(f"  ❌ {doc}")
            errores.append(f"Falta: {doc}")
    
    # Scripts Python principales
    print("\n🐍 Verificando scripts principales...")
    scripts = [
        "main_pipeline.py",
        "ejemplo_uso.py"
    ]
    
    for script in scripts:
        if (raiz / script).exists():
            print(f"  ✅ {script}")
        else:
            print(f"  ❌ {script}")
            errores.append(f"Falta: {script}")
    
    # Módulos Python
    print("\n📦 Verificando módulos Python...")
    modulos = [
        "src/__init__.py",
        "src/data/__init__.py",
        "src/data/load_data.py",
        "src/data/integrate_mdm.py",
        "src/features/__init__.py",
        "src/features/engineering.py",
        "src/features/preprocessing.py",
        "src/models/__init__.py",
        "src/models/train.py",
        "src/models/predict.py"
    ]
    
    for modulo in modulos:
        if (raiz / modulo).exists():
            print(f"  ✅ {modulo}")
        else:
            print(f"  ❌ {modulo}")
            errores.append(f"Falta: {modulo}")
    
    # Notebooks
    print("\n📓 Verificando notebooks...")
    notebooks = [
        "notebooks/01_business_understanding.ipynb",
        "notebooks/02_data_exploration.ipynb"
    ]
    
    for nb in notebooks:
        if (raiz / nb).exists():
            print(f"  ✅ {nb}")
        else:
            print(f"  ⚠️ {nb} (opcional)")
            advertencias.append(f"Opcional: {nb}")
    
    # Estructura de carpetas
    print("\n📁 Verificando estructura de carpetas...")
    carpetas = [
        "data",
        "notebooks",
        "src",
        "src/data",
        "src/features",
        "src/models",
        "src/evaluation",
        "src/deployment",
        "models",
        "reports",
        "reports/figures"
    ]
    
    for carpeta in carpetas:
        if (raiz / carpeta).is_dir():
            print(f"  ✅ {carpeta}/")
        else:
            print(f"  ❌ {carpeta}/")
            errores.append(f"Falta carpeta: {carpeta}")
    
    # Archivos de datos (verificar que existen)
    print("\n💾 Verificando archivos de datos...")
    datos = [
        "data/datos_transaccionales_iot.csv",
        "data/MAESTRO_MATERIALES_SHOUGANG.xlsx",
        "data/MAESTRO_PROVEEDORES_SHOUGANG.xlsx"
    ]
    
    for dato in datos:
        if (raiz / dato).exists():
            size_mb = (raiz / dato).stat().st_size / (1024 * 1024)
            print(f"  ✅ {dato} ({size_mb:.2f} MB)")
        else:
            print(f"  ⚠️ {dato} (requerido para ejecución)")
            advertencias.append(f"Falta dato: {dato}")
    
    # Resumen
    print("\n" + "="*70)
    print("RESUMEN DE VERIFICACIÓN")
    print("="*70)
    
    if not errores and not advertencias:
        print("✅ TODO CORRECTO - Proyecto completo y listo para ejecución")
        print("\n🚀 Próximo paso:")
        print("   python main_pipeline.py")
    elif not errores:
        print(f"✅ ESTRUCTURA CORRECTA - {len(advertencias)} advertencias")
        print("\nAdvertencias:")
        for adv in advertencias:
            print(f"  ⚠️ {adv}")
        print("\n🚀 Próximo paso:")
        print("   python main_pipeline.py")
    else:
        print(f"❌ ERRORES ENCONTRADOS: {len(errores)}")
        print("\nErrores críticos:")
        for err in errores:
            print(f"  ❌ {err}")
        if advertencias:
            print(f"\nAdvertencias: {len(advertencias)}")
            for adv in advertencias:
                print(f"  ⚠️ {adv}")
    
    print("="*70)
    
    # Estadísticas
    print("\n📊 ESTADÍSTICAS DEL PROYECTO:")
    print("-"*70)
    
    # Contar archivos Python
    py_files = list(raiz.rglob("*.py"))
    py_files = [f for f in py_files if "__pycache__" not in str(f)]
    print(f"  Archivos Python: {len(py_files)}")
    
    # Contar archivos Markdown
    md_files = list(raiz.rglob("*.md"))
    print(f"  Archivos Markdown: {len(md_files)}")
    
    # Contar notebooks
    nb_files = list(raiz.rglob("*.ipynb"))
    nb_files = [f for f in nb_files if ".ipynb_checkpoints" not in str(f)]
    print(f"  Notebooks Jupyter: {len(nb_files)}")
    
    # Líneas de código (aproximado)
    total_lines = 0
    for py_file in py_files:
        try:
            with open(py_file, 'r', encoding='utf-8') as f:
                lines = len(f.readlines())
                total_lines += lines
        except:
            pass
    
    print(f"  Líneas de código (aprox): {total_lines:,}")
    
    print("-"*70)
    
    return len(errores) == 0


if __name__ == "__main__":
    exito = verificar_proyecto()
    
    if exito:
        print("\n✅ Verificación exitosa!")
        print("\n📚 Consulta INDICE.md para navegar la documentación")
        print("⚡ Consulta INICIO_RAPIDO.md para ejecutar en 5 minutos")
    else:
        print("\n❌ Hay problemas en la estructura del proyecto")
        print("   Revisa los errores arriba y corrige antes de ejecutar")
