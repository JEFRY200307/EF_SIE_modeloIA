# 🎯 Proyecto Completo CRISP-DM - Predicción de Fallas Críticas

## ✅ Resumen Ejecutivo

Se ha creado exitosamente un **proyecto completo de Machine Learning** siguiendo la metodología **CRISP-DM** para predecir fallas críticas en la flota de camiones de acarreo de Shougang Hierro Perú.

---

## 📂 Estructura Creada

```
EF_modeloIA/
│
├── 📄 readme.md                      # Contexto del negocio (original)
├── 📄 PROYECTO_ESTRUCTURA.md         # Arquitectura técnica detallada
├── 📄 INSTRUCCIONES.md               # Guía de ejecución paso a paso
├── 📄 requirements.txt               # 40+ dependencias Python
├── 📄 main_pipeline.py               # Script principal (ejecuta todo)
├── 📄 .gitignore                     # Control de versiones
│
├── 📁 data/                          # Datos del proyecto
│   ├── datos_transaccionales_iot.csv     # IoT (ya existente)
│   ├── MAESTRO_MATERIALES_SHOUGANG.xlsx  # MDM (ya existente)
│   ├── MAESTRO_PROVEEDORES_SHOUGANG.xlsx # MDM (ya existente)
│   └── processed/                        # Datos procesados (auto-generados)
│
├── 📁 notebooks/                     # Jupyter Notebooks (CRISP-DM)
│   ├── 01_business_understanding.ipynb   # Fase 1 ✅
│   ├── 02_data_exploration.ipynb         # Fase 2 (parcial)
│   ├── 03_data_preparation.ipynb         # Fase 3 (pendiente)
│   ├── 04_modeling.ipynb                 # Fase 4 (pendiente)
│   ├── 05_evaluation.ipynb               # Fase 5 (pendiente)
│   └── 06_deployment_demo.ipynb          # Fase 6 (pendiente)
│
├── 📁 src/                           # Código fuente modular
│   ├── 📁 data/
│   │   ├── __init__.py
│   │   ├── load_data.py              # Carga de CSV/Excel ✅
│   │   └── integrate_mdm.py          # Integración MDM v3 ✅
│   │
│   ├── 📁 features/
│   │   ├── __init__.py
│   │   ├── engineering.py            # Feature Engineering (RUL, etc.) ✅
│   │   └── preprocessing.py          # Scaling, Encoding ✅
│   │
│   └── 📁 models/
│       ├── __init__.py
│       ├── train.py                  # Entrenamiento (RF, XGBoost, LR) ✅
│       └── predict.py                # Sistema de predicción ✅
│
├── 📁 models/                        # Modelos entrenados (generados)
│   └── README.md
│
└── 📁 reports/                       # Reportes y visualizaciones
    └── figures/
```

---

## 🚀 Cómo Ejecutar el Proyecto

### **Opción 1: Pipeline Automatizado (Recomendado)**

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Ejecutar pipeline completo
python main_pipeline.py
```

Esto ejecutará automáticamente las **6 fases de CRISP-DM**:
1. ✅ Business Understanding
2. ✅ Data Understanding (carga de 3 fuentes)
3. ✅ Data Preparation (integración + feature engineering)
4. ✅ Modeling (Logistic Regression, Random Forest, XGBoost, Gradient Boosting)
5. ✅ Evaluation (métricas, selección del mejor modelo)
6. ✅ Deployment (exportación de modelo y metadata)

**Salida esperada:**
- `models/best_model.pkl` - Mejor modelo entrenado
- `models/scalers.pkl` - Preprocessors
- `models/deployment_info.json` - Métricas finales
- `reports/model_comparison.csv` - Comparación de modelos
- `data/processed/dataset_integrado.csv` - Dataset final
- `pipeline.log` - Log completo

---

### **Opción 2: Notebooks Interactivos (Exploración)**

```bash
jupyter notebook
```

Ejecutar notebooks en orden: `01` → `02` → `03` → `04` → `05` → `06`

---

## 🧠 Características Técnicas Implementadas

### **Fase 1: Business Understanding**
- ✅ Definición del problema como clasificación binaria
- ✅ Objetivos SMART: Recall ≥ 90%, F1 ≥ 85%, ROC-AUC ≥ 0.90
- ✅ Mapeo AS-IS → TO-BE (reactivo → predictivo)

### **Fase 2: Data Understanding**
- ✅ Carga de 3 fuentes: IoT + MDM Materiales + MDM Proveedores
- ✅ Validación de integridad referencial
- ✅ Análisis estadístico descriptivo
- ✅ Detección de outliers y valores faltantes

### **Fase 3: Data Preparation**
- ✅ **Integración MDM:** JOIN entre 3 fuentes con validación SCTR
- ✅ **Feature Engineering:**
  - `RUL` (Remaining Useful Life) = VidaUtil - HorasOperación
  - `RUL_pct` = Porcentaje de vida útil restante
  - `supply_chain_risk` = LeadTime × (1 - OTIF/100)
  - `temp_deviation`, `temp_critical`, `vibration_critical`
- ✅ **Preprocessing:**
  - Imputación de valores faltantes (mediana/moda)
  - Label Encoding de categóricos
  - StandardScaler para variables numéricas
  - Filtro de Estado='Activo' en materiales
- ✅ **Split estratificado:** Train (70%) / Validation (15%) / Test (15%)

### **Fase 4: Modeling**
- ✅ **Modelos implementados:**
  1. Logistic Regression (baseline)
  2. Random Forest (200 estimators, max_depth=20)
  3. XGBoost (con scale_pos_weight para desbalanceo)
  4. Gradient Boosting
- ✅ **Hyperparameter Tuning:** GridSearchCV opcional
- ✅ **Cross-Validation:** K-Fold (k=5)

### **Fase 5: Evaluation**
- ✅ **Métricas calculadas:**
  - Accuracy, Precision, Recall, F1-Score, ROC-AUC
  - Confusion Matrix
  - Cross-validation scores
- ✅ **Priorización:** Recall como métrica principal (minimizar FN)
- ✅ **Comparación automática** de todos los modelos
- ✅ **Selección del mejor modelo** según criterio de negocio

### **Fase 6: Deployment**
- ✅ **Serialización:** Modelo + Scalers + Encoders (joblib)
- ✅ **Sistema de predicción completo:**
  - Clasificación de alertas (NORMAL/ALERTA/CRÍTICA)
  - Validación SCTR automática
  - Lógica de escalamiento por Lead Time
  - Generación de recomendaciones de mantenimiento
- ✅ **Batch prediction** para toda la flota

---

## 📊 Lógica de Negocio Integrada

### **Variable Objetivo:** `falla_critica`
```python
falla_critica = 1 si cumple AL MENOS UNA:
  - temp_motor > 110°C
  - nivel_vibracion > 8.0 mm/s
  - RUL_pct < 5%
```

### **Niveles de Alerta:**
```python
CRÍTICA:  probabilidad >= 70% OR (probabilidad >= 50% AND LeadTime > 30 días)
ALERTA:   30% <= probabilidad < 70%
NORMAL:   probabilidad < 30%
```

### **Validación SCTR:**
```python
Si IngresoAMina = "Sí":
  REQUERIDO: SCTR = "Sí" AND SCTR_Vencimiento >= HOY
  Si falla → Bloquear generación de OT
```

---

## 🎓 Metodología Aplicada: CRISP-DM

```
┌─────────────────────────────────────────────────────────────┐
│                  METODOLOGÍA CRISP-DM                       │
│                                                             │
│  1. Business Understanding → Definir objetivos              │
│  2. Data Understanding     → Analizar fuentes               │
│  3. Data Preparation       → Limpiar, integrar, features    │
│  4. Modeling               → Entrenar algoritmos ML         │
│  5. Evaluation             → Comparar y validar             │
│  6. Deployment             → Exportar y desplegar           │
│                                                             │
│  ↻ Proceso iterativo                                        │
└─────────────────────────────────────────────────────────────┘
```

---

## 📦 Dependencias Clave (requirements.txt)

- **Core DS:** pandas, numpy, scipy
- **ML:** scikit-learn, xgboost, imbalanced-learn
- **Visualización:** matplotlib, seaborn, plotly
- **Excel:** openpyxl
- **Interpretabilidad:** shap, lime
- **Deployment:** flask, gunicorn
- **Monitoreo:** mlflow

---

## 📝 Archivos de Documentación

| Archivo | Propósito |
|---------|-----------|
| `readme.md` | Contexto del negocio, definición del problema |
| `PROYECTO_ESTRUCTURA.md` | Arquitectura técnica detallada, flujo de datos |
| `INSTRUCCIONES.md` | Guía paso a paso para ejecutar el proyecto |
| `RESUMEN_EJECUTIVO.md` | Este archivo (overview completo) |

---

## 🔧 Próximos Pasos (Opcionales)

1. **Completar notebooks interactivos** (03, 04, 05, 06)
2. **Crear API REST con Flask** (`src/deployment/api.py`)
3. **Dashboard en Power BI/Tableau** para visualización en tiempo real
4. **Implementar data drift monitoring** (MLflow)
5. **Integración con SAP/sistema ERP** de Shougang

---

## ✅ Estado del Proyecto

| Componente | Estado |
|------------|--------|
| Estructura de carpetas | ✅ Completo |
| requirements.txt | ✅ Completo |
| Módulos Python (src/) | ✅ Completo |
| Pipeline principal | ✅ Completo |
| Notebook Fase 1 | ✅ Completo |
| Notebook Fase 2 | 🟡 Parcial |
| Notebooks Fase 3-6 | ⏳ Pendiente (opcional) |
| Documentación | ✅ Completo |

---

## 👥 Información del Proyecto

**Curso:** Sistemas Integrados Empresariales (GE703) - UNI  
**Empresa:** Shougang Hierro Perú S.A.A.  
**Grupo:** 4  
**Fecha:** Diciembre 2025  

**Objetivo:** Reducir paradas no planificadas en 30% mediante predicción de fallas críticas.

---

## 📧 Soporte

Para preguntas técnicas:
1. Revisar `INSTRUCCIONES.md` para troubleshooting
2. Revisar `pipeline.log` para debugging
3. Revisar `PROYECTO_ESTRUCTURA.md` para arquitectura

---

**🎉 ¡Proyecto listo para ejecución y presentación!**
