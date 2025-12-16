# 🎨 DIAGRAMA VISUAL DEL PROYECTO

## 📊 Arquitectura del Sistema

```
┌────────────────────────────────────────────────────────────────────────┐
│                    SISTEMA DE PREDICCIÓN DE FALLAS                     │
│                      Shougang Hierro Perú S.A.A.                       │
└────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                          CAPA DE DATOS (INPUT)                          │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌─────────────────┐  ┌──────────────────┐  ┌──────────────────┐      │
│  │  Sensores IoT   │  │ MDM Materiales   │  │ MDM Proveedores  │      │
│  │  (Telemetría)   │  │  (VidaUtil,etc)  │  │ (LeadTime,SCTR)  │      │
│  └────────┬────────┘  └────────┬─────────┘  └────────┬─────────┘      │
│           │                    │                      │                │
│           │  datos_trans...csv │  MAESTRO_MAT...xlsx  │  MAESTRO...   │
│           └────────────────────┴──────────────────────┘                │
│                                 ↓                                       │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                    CAPA DE PROCESAMIENTO (PIPELINE)                     │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  📦 FASE 1: CARGA DE DATOS                                              │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  src/data/load_data.py                                         │    │
│  │  ✓ DataLoader.load_all_data()                                  │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                ↓                                        │
│  🔗 FASE 2: INTEGRACIÓN MDM                                             │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  src/data/integrate_mdm.py                                     │    │
│  │  ✓ JOIN IoT + Materiales + Proveedores                         │    │
│  │  ✓ Validación SCTR                                             │    │
│  │  ✓ Filtro Estado='Activo'                                      │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                ↓                                        │
│  ⚙️ FASE 3: FEATURE ENGINEERING                                         │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  src/features/engineering.py                                   │    │
│  │  ✓ RUL = VidaUtil - HorasOp                                    │    │
│  │  ✓ supply_chain_risk = LeadTime × (1 - OTIF/100)              │    │
│  │  ✓ temp_critical, vibration_critical                           │    │
│  │  ✓ falla_critica (TARGET)                                      │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                ↓                                        │
│  🔨 FASE 4: PREPROCESAMIENTO                                            │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  src/features/preprocessing.py                                 │    │
│  │  ✓ Imputación (mediana/moda)                                   │    │
│  │  ✓ Label Encoding                                              │    │
│  │  ✓ StandardScaler                                              │    │
│  │  ✓ Train/Val/Test Split (70/15/15)                             │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                ↓                                        │
│  🤖 FASE 5: MODELADO ML                                                 │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  src/models/train.py                                           │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │    │
│  │  │   Logistic   │  │    Random    │  │   XGBoost    │         │    │
│  │  │  Regression  │  │    Forest    │  │              │         │    │
│  │  └──────────────┘  └──────────────┘  └──────────────┘         │    │
│  │  ┌──────────────┐                                              │    │
│  │  │  Gradient    │  ← GridSearchCV (opcional)                   │    │
│  │  │  Boosting    │                                              │    │
│  │  └──────────────┘                                              │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                ↓                                        │
│  📈 FASE 6: EVALUACIÓN                                                  │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  ✓ Accuracy, Precision, Recall, F1, ROC-AUC                    │    │
│  │  ✓ Cross-Validation (K-Fold)                                   │    │
│  │  ✓ Confusion Matrix                                            │    │
│  │  ✓ Selección del mejor modelo (max Recall)                     │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                ↓                                        │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                       CAPA DE DESPLIEGUE (OUTPUT)                       │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  💾 ARTEFACTOS GENERADOS:                                               │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  models/best_model.pkl          ← Modelo entrenado             │    │
│  │  models/scalers.pkl             ← Preprocessors                │    │
│  │  models/deployment_info.json    ← Métricas y metadata          │    │
│  │  reports/model_comparison.csv   ← Comparación de modelos       │    │
│  │  data/processed/dataset_int.csv ← Dataset final                │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                ↓                                        │
│  🔮 SISTEMA DE PREDICCIÓN:                                              │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │  src/models/predict.py                                         │    │
│  │                                                                 │    │
│  │  Input: Datos de camión (temp, vibración, horas, etc.)         │    │
│  │  ↓                                                              │    │
│  │  [Modelo ML] → Probabilidad de falla (0-1)                     │    │
│  │  ↓                                                              │    │
│  │  [Clasificador de Alerta] ────────┐                            │    │
│  │     - Probabilidad >= 70% ───→ CRÍTICA                         │    │
│  │     - 30% <= Prob < 70%   ───→ ALERTA                          │    │
│  │     - Probabilidad < 30%  ───→ NORMAL                          │    │
│  │                                   │                             │    │
│  │  ┌────────────────────────────────┘                            │    │
│  │  ↓                                                              │    │
│  │  [Validación SCTR] ──→ ¿IngresoAMina='Sí'?                     │    │
│  │     - Sí → Verificar SCTR vigente                              │    │
│  │     - No → Aprobar                                             │    │
│  │  ↓                                                              │    │
│  │  [Escalamiento por Lead Time] ──→ ¿LeadTime > 30 días?         │    │
│  │     - Sí + Prob >= 50% → CRÍTICA                               │    │
│  │  ↓                                                              │    │
│  │  Output:                                                        │    │
│  │  {                                                              │    │
│  │    "truck_id": "C-790",                                         │    │
│  │    "failure_probability": 0.87,                                 │    │
│  │    "alert_level": "CRÍTICA",                                    │    │
│  │    "actions": [                                                 │    │
│  │      "Suspender operación inmediatamente",                      │    │
│  │      "Inspección mecánica urgente",                             │    │
│  │      "Verificar disponibilidad de repuestos"                    │    │
│  │    ],                                                           │    │
│  │    "diagnosis": ["Temp: 115.5°C", "Vibración: 9.2 mm/s"]       │    │
│  │  }                                                              │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                         INTEGRACIÓN CON SAP/ERP                         │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌──────────────┐                                                       │
│  │  ALERTA      │                                                       │
│  │  CRÍTICA     │                                                       │
│  └──────┬───────┘                                                       │
│         │                                                               │
│         ↓                                                               │
│  ┌─────────────────────────────────────────┐                           │
│  │   SAP PM (Plant Maintenance)            │                           │
│  │   ┌───────────────────────────────┐     │                           │
│  │   │ Generar Orden de Trabajo      │     │                           │
│  │   │ - Tipo: Preventivo Urgente    │     │                           │
│  │   │ - Camión: C-790               │     │                           │
│  │   │ - Prioridad: ALTA             │     │                           │
│  │   └───────────────────────────────┘     │                           │
│  └─────────────────────────────────────────┘                           │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Flujo de Ejecución (main_pipeline.py)

```
START
  │
  ├─→ [1] Business Understanding
  │      └─ Cargar objetivos y contexto
  │
  ├─→ [2] Data Understanding
  │      ├─ Cargar datos IoT (CSV)
  │      ├─ Cargar Maestro Materiales (Excel hoja 1)
  │      └─ Cargar Maestro Proveedores (Excel hoja 1)
  │
  ├─→ [3] Data Preparation
  │      ├─ Integrar 3 fuentes (JOIN)
  │      ├─ Feature Engineering (RUL, risk, etc.)
  │      ├─ Preprocesamiento (imputar, escalar, encodear)
  │      └─ Split Train/Val/Test (70/15/15)
  │
  ├─→ [4] Modeling
  │      ├─ Entrenar Logistic Regression
  │      ├─ Entrenar Random Forest
  │      ├─ Entrenar XGBoost
  │      ├─ Entrenar Gradient Boosting
  │      └─ (Opcional) Hyperparameter Tuning
  │
  ├─→ [5] Evaluation
  │      ├─ Calcular métricas (Recall, F1, ROC-AUC)
  │      ├─ Cross-Validation
  │      ├─ Comparar modelos
  │      └─ Seleccionar mejor (max Recall)
  │
  ├─→ [6] Deployment
  │      ├─ Guardar best_model.pkl
  │      ├─ Guardar scalers.pkl
  │      ├─ Crear deployment_info.json
  │      └─ Generar reporte
  │
END (✅ Modelo listo para producción)
```

---

## 📁 Estructura de Archivos (Vista en Árbol)

```
EF_modeloIA/
│
├── 📄 readme.md                     ← Contexto del negocio ⭐
├── 📄 PROYECTO_ESTRUCTURA.md        ← Arquitectura técnica ⭐
├── 📄 INSTRUCCIONES.md              ← Guía de ejecución ⭐
├── 📄 RESUMEN_EJECUTIVO.md          ← Overview completo ⭐
├── 📄 DIAGRAMA_VISUAL.md            ← Este archivo ⭐
├── 📄 requirements.txt              ← Dependencias Python
├── 📄 main_pipeline.py              ← EJECUTAR ESTO PRIMERO ⭐⭐⭐
├── 📄 ejemplo_uso.py                ← Demo de uso
├── 📄 .gitignore                    ← Control de versiones
│
├── 📁 data/                         ← DATOS DEL PROYECTO
│   ├── datos_transaccionales_iot.csv       (ya existe)
│   ├── MAESTRO_MATERIALES_SHOUGANG.xlsx    (ya existe)
│   ├── MAESTRO_PROVEEDORES_SHOUGANG.xlsx   (ya existe)
│   └── processed/                          (auto-generado)
│       ├── dataset_integrado.csv
│       ├── X_train.csv
│       ├── X_test.csv
│       ├── y_train.csv
│       └── y_test.csv
│
├── 📁 notebooks/                    ← JUPYTER NOTEBOOKS
│   ├── 01_business_understanding.ipynb  ✅
│   ├── 02_data_exploration.ipynb        🟡 Parcial
│   ├── 03_data_preparation.ipynb        (opcional)
│   ├── 04_modeling.ipynb                (opcional)
│   ├── 05_evaluation.ipynb              (opcional)
│   └── 06_deployment_demo.ipynb         (opcional)
│
├── 📁 src/                          ← CÓDIGO FUENTE ⭐
│   ├── __init__.py
│   │
│   ├── 📁 data/
│   │   ├── __init__.py
│   │   ├── load_data.py             ✅ Carga CSV/Excel
│   │   └── integrate_mdm.py         ✅ JOIN + Validaciones
│   │
│   ├── 📁 features/
│   │   ├── __init__.py
│   │   ├── engineering.py           ✅ RUL, risk, etc.
│   │   └── preprocessing.py         ✅ Escalar, encodear
│   │
│   ├── 📁 models/
│   │   ├── __init__.py
│   │   ├── train.py                 ✅ 4 algoritmos ML
│   │   └── predict.py               ✅ Sistema de predicción
│   │
│   ├── 📁 evaluation/               (vacío - expandible)
│   └── 📁 deployment/               (vacío - expandible)
│
├── 📁 models/                       ← MODELOS ENTRENADOS (auto-generado)
│   ├── README.md
│   ├── best_model.pkl               (generado por pipeline)
│   ├── scalers.pkl                  (generado por pipeline)
│   ├── encoders.pkl                 (generado por pipeline)
│   └── deployment_info.json         (generado por pipeline)
│
└── 📁 reports/                      ← REPORTES (auto-generado)
    ├── model_comparison.csv         (generado por pipeline)
    └── figures/                     (visualizaciones)
```

---

## 🎯 Checklist de Ejecución

### ✅ ANTES DE EJECUTAR:
- [ ] Python 3.9+ instalado
- [ ] Archivos en `data/`:
  - [ ] datos_transaccionales_iot.csv
  - [ ] MAESTRO_MATERIALES_SHOUGANG.xlsx
  - [ ] MAESTRO_PROVEEDORES_SHOUGANG.xlsx
- [ ] Instalar dependencias: `pip install -r requirements.txt`

### ✅ EJECUCIÓN:
- [ ] Ejecutar: `python main_pipeline.py`
- [ ] Esperar ~5-10 minutos (sin tuning)
- [ ] Revisar log en `pipeline.log`

### ✅ VERIFICAR SALIDA:
- [ ] `models/best_model.pkl` creado
- [ ] `models/scalers.pkl` creado
- [ ] `models/deployment_info.json` creado
- [ ] `reports/model_comparison.csv` creado
- [ ] `data/processed/dataset_integrado.csv` creado
- [ ] Métricas cumplen objetivos:
  - [ ] Recall ≥ 90%
  - [ ] F1-Score ≥ 85%
  - [ ] ROC-AUC ≥ 0.90

### ✅ HACER PREDICCIONES:
- [ ] Revisar `ejemplo_uso.py` para código de ejemplo
- [ ] Usar `src/models/predict.py` para producción

---

## 🚨 Tabla de Reglas de Negocio

| Condición | Resultado | Acción |
|-----------|-----------|--------|
| `temp_motor > 110°C` | `falla_critica = 1` | ⚠️ Alerta térmica |
| `nivel_vibracion > 8.0 mm/s` | `falla_critica = 1` | ⚠️ Alerta mecánica |
| `RUL_pct < 5%` | `falla_critica = 1` | ⚠️ Fin de vida útil |
| `probability >= 0.7` | `alert = CRÍTICA` | 🔴 Suspender operación |
| `probability >= 0.5 AND LeadTime > 30` | `alert = CRÍTICA` | 🔴 Riesgo de desabastecimiento |
| `IngresoAMina = 'Sí' AND SCTR vencido` | `bloquear OT` | ❌ No cumple compliance |

---

## 📞 Contactos y Referencias

- **Documentación Principal:** `PROYECTO_ESTRUCTURA.md`
- **Guía de Ejecución:** `INSTRUCCIONES.md`
- **Resumen Ejecutivo:** `RESUMEN_EJECUTIVO.md`
- **Contexto de Negocio:** `readme.md`

---

**🎉 ¡Sistema listo para ejecución y demostración!**
