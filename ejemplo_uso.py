"""
Ejemplo de uso rápido del sistema de predicción.
Este script demuestra cómo usar el proyecto una vez entrenado.

Autor: Grupo 4 - GE703 UNI
"""

import pandas as pd
import numpy as np
from datetime import datetime

print("="*70)
print("EJEMPLO DE USO - SISTEMA DE PREDICCIÓN DE FALLAS CRÍTICAS")
print("Shougang Hierro Perú S.A.A.")
print("="*70)

# ============================================================================
# PASO 1: ENTRENAR EL MODELO (EJECUTAR UNA SOLA VEZ)
# ============================================================================

print("\n📝 PASO 1: Entrenamiento del Modelo")
print("-" * 70)
print("Para entrenar el modelo, ejecutar:")
print("  python main_pipeline.py")
print("\nEsto generará:")
print("  - models/best_model.pkl")
print("  - models/scalers.pkl")
print("  - models/deployment_info.json")
print("-" * 70)

# ============================================================================
# PASO 2: HACER PREDICCIONES (PRODUCCIÓN)
# ============================================================================

print("\n🔮 PASO 2: Hacer Predicciones")
print("-" * 70)

# Simular datos de telemetría de un camión
print("\n📊 Datos de ejemplo (simulación de sensores IoT):")

camiones_ejemplo = [
    {
        'id': 'C-785',
        'temp_motor': 95.2,
        'vibracion': 3.8,
        'horas_op': 15200,
        'estado': '✅ NORMAL'
    },
    {
        'id': 'C-790',
        'temp_motor': 112.5,
        'vibracion': 8.9,
        'horas_op': 21500,
        'estado': '⚠️ CRÍTICO'
    },
    {
        'id': 'C-782',
        'temp_motor': 102.1,
        'vibracion': 6.2,
        'horas_op': 18300,
        'estado': '🟡 ALERTA'
    }
]

for camion in camiones_ejemplo:
    print(f"\n{camion['id']} ({camion['estado']}):")
    print(f"  Temperatura: {camion['temp_motor']:.1f}°C")
    print(f"  Vibración: {camion['vibracion']:.1f} mm/s")
    print(f"  Horas operación: {camion['horas_op']:,}")

print("\n" + "-" * 70)

# ============================================================================
# CÓDIGO DE PREDICCIÓN (DESCOMENTAR DESPUÉS DE ENTRENAR)
# ============================================================================

print("\n💻 Código para usar el modelo entrenado:")
print("-" * 70)

codigo_ejemplo = """
# Importar sistema de predicción
from src.models.predict import FailurePredictionSystem
import pandas as pd

# Cargar modelo entrenado
system = FailurePredictionSystem(
    model_path='models/best_model.pkl',
    scaler_path='models/scalers.pkl'
)

# Datos del camión (obtener de sensores IoT en tiempo real)
truck_data = {
    'temp_motor_avg': 112.5,
    'vibracion_eje': 8.9,
    'horas_operacion': 21500,
    'RUL_pct': 3.2,
    'LeadTimePromedioDias': 35,
    'OTIF_12m_Porc': 78.5
}

# Convertir a DataFrame
X = pd.DataFrame([truck_data])

# PREDECIR
probability = system.predict_failure_probability(X)[0]
alert_level = system.classify_alert_level(
    probability, 
    lead_time_days=truck_data['LeadTimePromedioDias']
)

# RESULTADO
print(f"Probabilidad de Falla: {probability*100:.2f}%")
print(f"Nivel de Alerta: {alert_level}")

if alert_level == 'CRÍTICA':
    print("🚨 ACCIÓN REQUERIDA: Suspender operación y realizar inspección urgente")
elif alert_level == 'ALERTA':
    print("⚠️ PROGRAMAR: Mantenimiento preventivo en 24-48h")
else:
    print("✅ Continuar operación normal")
"""

print(codigo_ejemplo)
print("-" * 70)

# ============================================================================
# INTERPRETACIÓN DE RESULTADOS
# ============================================================================

print("\n📈 INTERPRETACIÓN DE NIVELES DE ALERTA:")
print("-" * 70)

niveles = [
    {
        'nivel': '🟢 NORMAL',
        'probabilidad': '< 30%',
        'accion': 'Continuar monitoreo rutinario'
    },
    {
        'nivel': '🟡 ALERTA',
        'probabilidad': '30% - 70%',
        'accion': 'Programar mantenimiento preventivo en 24-48h'
    },
    {
        'nivel': '🔴 CRÍTICA',
        'probabilidad': '> 70% o riesgo de desabastecimiento',
        'accion': 'Suspender operación inmediatamente e inspeccionar'
    }
]

for nivel_info in niveles:
    print(f"\n{nivel_info['nivel']}")
    print(f"  Probabilidad: {nivel_info['probabilidad']}")
    print(f"  Acción: {nivel_info['accion']}")

print("\n" + "-" * 70)

# ============================================================================
# FLUJO DE TRABAJO RECOMENDADO
# ============================================================================

print("\n🔄 FLUJO DE TRABAJO EN PRODUCCIÓN:")
print("-" * 70)

flujo = """
1️⃣ INGESTA (cada 5 minutos)
   └─ Leer datos de ECU (Electronic Control Unit)
   └─ Almacenar en base de datos

2️⃣ PREDICCIÓN (al inicio de cada turno)
   └─ Cargar datos de últimas 24h
   └─ Ejecutar modelo de predicción
   └─ Generar alertas

3️⃣ VALIDACIÓN (automática)
   └─ Verificar SCTR de proveedores
   └─ Validar disponibilidad de repuestos
   └─ Consultar Lead Time

4️⃣ DECISIÓN (basada en alerta)
   └─ CRÍTICA → Suspender + OT urgente
   └─ ALERTA → Programar mantenimiento
   └─ NORMAL → Continuar operación

5️⃣ FEEDBACK (cierre de ciclo)
   └─ Registrar si ocurrió falla real
   └─ Re-entrenar modelo mensualmente
"""

print(flujo)
print("-" * 70)

# ============================================================================
# INTEGRACIÓN CON SISTEMAS EXISTENTES
# ============================================================================

print("\n🔗 INTEGRACIÓN CON SAP/ERP:")
print("-" * 70)

integracion = """
┌─────────────────┐
│  Sensores IoT   │ ──┐
└─────────────────┘   │
                      ├─→ [Modelo ML] ──→ [Alertas]
┌─────────────────┐   │                       │
│  SAP (Maestros) │ ──┘                       │
└─────────────────┘                           │
                                              ↓
                                    ┌──────────────────┐
                                    │ SAP PM (Órdenes  │
                                    │ de Trabajo)      │
                                    └──────────────────┘
"""

print(integracion)
print("-" * 70)

# ============================================================================
# MÉTRICAS DE ÉXITO
# ============================================================================

print("\n🎯 MÉTRICAS DE ÉXITO DEL PROYECTO:")
print("-" * 70)

metricas = """
TÉCNICAS (Modelo ML):
  ✓ Recall ≥ 90%         → Detectar mínimo 9 de cada 10 fallas reales
  ✓ F1-Score ≥ 85%       → Balance entre precisión y cobertura
  ✓ ROC-AUC ≥ 0.90       → Excelente capacidad discriminatoria

NEGOCIO (Operación Minera):
  ✓ Reducir paradas no planificadas en 30%
  ✓ Disminuir costos de mantenimiento correctivo en 25%
  ✓ Mejorar OTIF de 87% a 95%
  ✓ Aumentar disponibilidad mecánica de 82% a 92%
  ✓ Incrementar MTBF de 340h a 500h

FINANCIERO:
  ✓ Ahorro estimado: $450,000 USD/año
    - Reducción de 6 paradas/mes × $15,000/parada = $90k/mes
    - Optimización de mantenimiento: $10k/mes
"""

print(metricas)
print("-" * 70)

# ============================================================================
# RECURSOS Y DOCUMENTACIÓN
# ============================================================================

print("\n📚 DOCUMENTACIÓN DEL PROYECTO:")
print("-" * 70)

documentos = [
    ('readme.md', 'Contexto del negocio y definición del problema'),
    ('PROYECTO_ESTRUCTURA.md', 'Arquitectura técnica y flujo de datos'),
    ('INSTRUCCIONES.md', 'Guía paso a paso para ejecutar'),
    ('RESUMEN_EJECUTIVO.md', 'Overview completo del proyecto'),
    ('requirements.txt', 'Dependencias Python necesarias'),
    ('main_pipeline.py', 'Script principal (CRISP-DM completo)'),
    ('notebooks/', 'Exploración interactiva (Jupyter)'),
    ('src/', 'Código fuente modular'),
]

for doc, desc in documentos:
    print(f"  📄 {doc:30} → {desc}")

print("-" * 70)

# ============================================================================
# CONCLUSIÓN
# ============================================================================

print("\n🎓 CONCLUSIÓN:")
print("="*70)

conclusion = """
Este proyecto implementa un sistema completo de Machine Learning para
predicción de fallas críticas, siguiendo las mejores prácticas de 
Data Science (metodología CRISP-DM) e integrando:

  ✓ Datos en tiempo real (IoT + Telemetría)
  ✓ Maestros de Datos (MDM v3)
  ✓ Lógica de negocio (SCTR, Lead Time, OTIF)
  ✓ Múltiples algoritmos (RF, XGBoost, LR, GB)
  ✓ Sistema de alertas automatizado
  ✓ Validaciones de compliance

PRÓXIMO PASO:
  👉 python main_pipeline.py
  
Para entrenar el modelo y comenzar a hacer predicciones.
"""

print(conclusion)
print("="*70)

print("\n✅ Proyecto listo para ejecución!")
print(f"📅 Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("\n🚀 ¡Buena suerte con el proyecto!")
print("="*70 + "\n")
