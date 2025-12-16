# Estructura del Proyecto - Predicción de Fallas Críticas en Flota Minera

## 📋 Resumen
Este proyecto implementa un modelo de Machine Learning para predecir fallas críticas en camiones de acarreo de Shougang Hierro Perú, siguiendo la metodología **CRISP-DM** (Cross-Industry Standard Process for Data Mining).

---

## 🏗️ Arquitectura del Proyecto

```
EF_modeloIA/
│
├── 📁 data/                              # Datos del proyecto (NO versionar datos sensibles)
│   ├── datos_transaccionales_iot.csv     # Telemetría de sensores IoT (500+ registros)
│   ├── MAESTRO_MATERIALES_SHOUGANG.xlsx  # MDM v3: Catálogo de repuestos y materiales
│   ├── MAESTRO_PROVEEDORES_SHOUGANG.xlsx # MDM v3: Información de proveedores
│   └── processed/                        # Datos preprocesados (generados por pipeline)
│       ├── dataset_integrado.csv         # Dataset final con features engineering
│       ├── X_train.csv                   # Features de entrenamiento
│       ├── X_test.csv                    # Features de prueba
│       ├── y_train.csv                   # Labels de entrenamiento
│       └── y_test.csv                    # Labels de prueba
│
├── 📁 notebooks/                         # Jupyter Notebooks (Experimentación)
│   ├── 01_business_understanding.ipynb   # CRISP-DM Fase 1: Análisis del negocio
│   ├── 02_data_exploration.ipynb         # CRISP-DM Fase 2: EDA y estadística descriptiva
│   ├── 03_data_preparation.ipynb         # CRISP-DM Fase 3: Limpieza y feature engineering
│   ├── 04_modeling.ipynb                 # CRISP-DM Fase 4: Entrenamiento de modelos
│   ├── 05_evaluation.ipynb               # CRISP-DM Fase 5: Métricas y validación
│   └── 06_deployment_demo.ipynb          # CRISP-DM Fase 6: Demostración de despliegue
│
├── 📁 src/                               # Código fuente modularizado (Producción)
│   ├── 📁 data/
│   │   ├── load_data.py                  # Carga de datos desde CSV/Excel
│   │   └── integrate_mdm.py              # Integración con Maestros (MDM v3)
│   │
│   ├── 📁 features/
│   │   ├── engineering.py                # Feature engineering (RUL, agregaciones)
│   │   ├── preprocessing.py              # Escalado, encoding, imputación
│   │   └── selection.py                  # Selección de variables relevantes
│   │
│   ├── 📁 models/
│   │   ├── train.py                      # Pipeline de entrenamiento
│   │   ├── predict.py                    # Función de predicción
│   │   └── hyperparameter_tuning.py      # GridSearch/RandomSearch
│   │
│   ├── 📁 evaluation/
│   │   ├── metrics.py                    # Cálculo de métricas (ROC-AUC, F1, etc.)
│   │   ├── cross_validation.py           # K-Fold y validación estratificada
│   │   └── interpretability.py           # SHAP values, feature importance
│   │
│   └── 📁 deployment/
│       ├── api.py                        # Flask API para predicciones en tiempo real
│       ├── batch_prediction.py           # Predicción por lotes (batch processing)
│       └── model_serialization.py        # Guardar/cargar modelo (pickle/joblib)
│
├── 📁 models/                            # Modelos entrenados (artefactos)
│   ├── random_forest_v1.pkl              # Modelo Random Forest
│   ├── xgboost_v1.pkl                    # Modelo XGBoost
│   ├── logistic_regression_v1.pkl        # Modelo Logistic Regression
│   ├── best_model.pkl                    # Mejor modelo según evaluación
│   └── scaler.pkl                        # StandardScaler ajustado
│
├── 📁 reports/                           # Reportes y visualizaciones
│   ├── figures/                          # Gráficos generados
│   │   ├── correlation_matrix.png        # Matriz de correlación
│   │   ├── feature_importance.png        # Importancia de variables
│   │   ├── roc_curve.png                 # Curva ROC
│   │   └── confusion_matrix.png          # Matriz de confusión
│   ├── eda_report.html                   # Reporte automático (pandas-profiling)
│   └── model_performance.pdf             # Resumen ejecutivo de resultados
│
├── 📄 readme.md                          # Documentación principal (contexto del negocio)
├── 📄 PROYECTO_ESTRUCTURA.md             # Este archivo (arquitectura del proyecto)
├── 📄 requirements.txt                   # Dependencias de Python
└── 📄 .gitignore                         # Archivos a excluir de control de versiones
```

---

## 🔄 Metodología CRISP-DM Aplicada

### **Fase 1: Comprensión del Negocio (Business Understanding)**
**Archivo:** `notebooks/01_business_understanding.ipynb`

**Objetivos:**
- Entender el contexto operativo de Shougang Hierro Perú
- Definir métricas de éxito del modelo (Precision, Recall para minimizar falsos negativos)
- Mapear el proceso AS-IS vs TO-BE (proceso reactivo → predictivo)

**Entregables:**
- Documento de objetivos del proyecto
- Definición de KPIs de negocio (OTIF, Costo de Mantenimiento)

---

### **Fase 2: Comprensión de los Datos (Data Understanding)**
**Archivo:** `notebooks/02_data_exploration.ipynb`

**Actividades:**
1. **Carga de datos:**
   - `datos_transaccionales_iot.csv`: Telemetría de sensores (temp_motor, nivel_vibracion, horas_operacion)
   - `MAESTRO_MATERIALES_SHOUGANG.xlsx` (Hoja 1): Catálogo de repuestos con vida útil teórica
   - `MAESTRO_PROVEEDORES_SHOUGANG.xlsx` (Hoja 1): Información de Lead Time y OTIF

2. **Análisis Exploratorio (EDA):**
   - Estadísticas descriptivas (media, mediana, desviación estándar)
   - Distribución de variables (histogramas, boxplots)
   - Detección de outliers (método IQR, Z-score)
   - Correlación entre features (heatmap de correlación)
   - Análisis de la variable objetivo (`falla_critica`: desbalanceo de clases)

3. **Calidad de Datos:**
   - Valores faltantes (missing values)
   - Duplicados
   - Integridad referencial entre datasets

**Herramientas:** `pandas`, `matplotlib`, `seaborn`, `pandas-profiling`

---

### **Fase 3: Preparación de Datos (Data Preparation)**
**Archivo:** `notebooks/03_data_preparation.ipynb`  
**Módulos:** `src/data/`, `src/features/`

**Pipeline de Preparación:**

1. **Integración de Fuentes:**
   - JOIN entre IoT, Maestro de Materiales y Maestro de Proveedores
   - Campo de enlace: `id_camion` → `MaterialID` → `ProveedorRUC`

2. **Feature Engineering:**
   - **RUL (Remaining Useful Life):** `vida_util_teorica - horas_operacion`
   - **Agregaciones temporales:** `temp_motor_avg` (últimas 24h), `vibracion_max` (pico)
   - **Variables de riesgo:** `lead_time_risk` = `LeadTimePromedioDias > 30`
   - **Encoder categóricos:** One-Hot Encoding para `id_camion`, `SubTipoMaterial`

3. **Limpieza:**
   - Imputación de valores faltantes (mediana para numéricos, moda para categóricos)
   - Filtro de registros con `Estado = "Activo"` en Maestro de Materiales
   - Eliminación de outliers extremos (>3σ)

4. **Normalización:**
   - `StandardScaler` para variables numéricas (temp_motor, nivel_vibracion)
   - MinMaxScaler para horas_operacion (rango 0-1)

5. **Balanceo de Clases:**
   - SMOTE (Synthetic Minority Over-sampling) si hay desbalanceo >70%
   - Estratificación en train/test split (80/20)

**Salida:** `data/processed/dataset_integrado.csv`

---

### **Fase 4: Modelado (Modeling)**
**Archivo:** `notebooks/04_modeling.ipynb`  
**Módulo:** `src/models/train.py`

**Modelos a Evaluar:**

1. **Logistic Regression** (Baseline)
   - Interpretable, rápido
   - Adecuado para relaciones lineales

2. **Random Forest Classifier**
   - Robusto a outliers
   - Feature importance nativo
   - Hiperparámetros: `n_estimators`, `max_depth`, `min_samples_split`

3. **XGBoost Classifier**
   - Estado del arte en datos tabulares
   - Maneja desbalanceo con `scale_pos_weight`
   - Hiperparámetros: `learning_rate`, `max_depth`, `subsample`

**Estrategia de Entrenamiento:**
- Train/Test Split: 80/20 (estratificado)
- Cross-Validation: K-Fold (k=5) para evitar overfitting
- Hyperparameter Tuning: GridSearchCV

**Criterio de Selección:**
- **Prioridad:** Maximizar **Recall** (minimizar falsos negativos → evitar fallas no detectadas)
- **Balance:** F1-Score (combina Precision y Recall)
- **AUC-ROC:** Capacidad de discriminación

---

### **Fase 5: Evaluación (Evaluation)**
**Archivo:** `notebooks/05_evaluation.ipynb`  
**Módulo:** `src/evaluation/metrics.py`

**Métricas Clave:**

| Métrica | Definición | Umbral Objetivo |
|---------|-----------|-----------------|
| **Accuracy** | % de predicciones correctas | >85% |
| **Precision** | TP / (TP + FP) | >80% |
| **Recall** | TP / (TP + FN) | **>90%** (crítico) |
| **F1-Score** | Media armónica Precision/Recall | >85% |
| **AUC-ROC** | Área bajo curva ROC | >0.90 |

**Análisis de Errores:**
- Matriz de Confusión (visualización de TP, TN, FP, FN)
- Análisis de falsos negativos (fallas no detectadas)
- Curva Precision-Recall

**Interpretabilidad:**
- **SHAP Values:** Explicar predicciones individuales
- **Feature Importance:** Ranking de variables más influyentes
- **Partial Dependence Plots:** Efecto de cada variable

**Validación de Negocio:**
- ¿El modelo cumple el objetivo de reducir paradas no planificadas?
- ¿Las alertas generadas son accionables por el equipo de mantenimiento?

---

### **Fase 6: Despliegue (Deployment)**
**Archivo:** `notebooks/06_deployment_demo.ipynb`  
**Módulo:** `src/deployment/`

**Componentes del Despliegue:**

1. **Serialización del Modelo:**
   ```python
   import joblib
   joblib.dump(best_model, 'models/best_model.pkl')
   joblib.dump(scaler, 'models/scaler.pkl')
   ```

2. **API REST (Flask):**
   - Endpoint: `POST /predict`
   - Input: JSON con datos de telemetría en tiempo real
   - Output: `{"id_camion": "C-790", "probabilidad_falla": 0.87, "alerta": "CRÍTICA"}`

3. **Predicción Batch:**
   - Script para procesar múltiples camiones al inicio de turno
   - Genera reporte CSV con recomendaciones de mantenimiento

4. **Integración con MDM:**
   - Validación automática de SCTR para proveedores
   - Escalamiento de alertas según `LeadTimePromedioDias`

**Monitoreo:**
- Logging de predicciones (MLflow/TensorBoard)
- Detección de data drift (distribución de features cambia con el tiempo)
- Re-entrenamiento periódico (mensual/trimestral)

---

## 🛠️ Instalación y Configuración

### **1. Clonar el Repositorio**
```bash
cd /c/Users/User/Documents/EF_modeloIA
```

### **2. Crear Entorno Virtual (Recomendado)**
```bash
python -m venv venv
source venv/Scripts/activate  # En Windows Git Bash
```

### **3. Instalar Dependencias**
```bash
pip install -r requirements.txt
```

### **4. Ejecutar Notebooks en Orden**
```bash
jupyter notebook
# Abrir notebooks/ y ejecutar del 01 al 06 secuencialmente
```

---

## 📊 Flujo de Datos

```
[Sensores IoT]          [MDM Materiales]       [MDM Proveedores]
      ↓                        ↓                       ↓
  ┌─────────────────────────────────────────────────────────┐
  │     src/data/integrate_mdm.py (JOIN & Validación)       │
  └─────────────────────────────────────────────────────────┘
                              ↓
  ┌─────────────────────────────────────────────────────────┐
  │  src/features/engineering.py (RUL, Agregaciones)        │
  └─────────────────────────────────────────────────────────┘
                              ↓
  ┌─────────────────────────────────────────────────────────┐
  │  src/features/preprocessing.py (Scaling, Encoding)      │
  └─────────────────────────────────────────────────────────┘
                              ↓
             [data/processed/dataset_integrado.csv]
                              ↓
  ┌─────────────────────────────────────────────────────────┐
  │         src/models/train.py (Random Forest, XGBoost)    │
  └─────────────────────────────────────────────────────────┘
                              ↓
  ┌─────────────────────────────────────────────────────────┐
  │    src/evaluation/metrics.py (ROC-AUC, F1, Recall)      │
  └─────────────────────────────────────────────────────────┘
                              ↓
                  [models/best_model.pkl]
                              ↓
  ┌─────────────────────────────────────────────────────────┐
  │   src/deployment/api.py (Flask REST API)                │
  └─────────────────────────────────────────────────────────┘
```

---

## 🎯 Variables Clave del Modelo

### **Features (X) - Variables Independientes:**
| Variable | Tipo | Fuente | Importancia Esperada |
|----------|------|--------|----------------------|
| `horas_operacion` | Numérica | IoT | ⭐⭐⭐⭐⭐ (Alta) |
| `temp_motor_avg` | Numérica | IoT | ⭐⭐⭐⭐ |
| `vibracion_eje` | Numérica | IoT | ⭐⭐⭐⭐⭐ (Alta) |
| `RUL` (engineered) | Numérica | Derivada | ⭐⭐⭐⭐⭐ (Crítica) |
| `SubTipoMaterial` | Categórica | MDM Materiales | ⭐⭐⭐ |
| `LeadTimePromedioDias` | Numérica | MDM Proveedores | ⭐⭐ |

### **Target (y) - Variable Dependiente:**
- **`falla_critica`**: Binaria (0 = Normal, 1 = Falla Inminente <24h)

---

## 🚀 Próximos Pasos (Roadmap)

1. ✅ **Fase 1-2:** Análisis de negocio y EDA  
2. ⏳ **Fase 3:** Preparación de datos y feature engineering  
3. ⏳ **Fase 4:** Entrenamiento de modelos (RF, XGBoost)  
4. ⏳ **Fase 5:** Evaluación y selección del mejor modelo  
5. ⏳ **Fase 6:** Despliegue de API Flask  
6. 🔜 **Extra:** Dashboard en Power BI/Tableau para visualización en tiempo real  

---

## 📝 Notas Técnicas

- **Lenguaje:** Python 3.9+
- **Framework ML:** scikit-learn, XGBoost
- **Almacenamiento de Modelos:** Joblib/Pickle
- **Control de Versiones:** Git (incluir `.gitignore` para archivos grandes)
- **Documentación:** Docstrings estilo Google

---

## 👥 Equipo de Desarrollo

- **Curso:** Sistemas Integrados Empresariales (GE703) - UNI
- **Cliente:** Shougang Hierro Perú S.A.A.
- **Grupo:** 4

---

## 📧 Contacto

Para consultas sobre el proyecto, referirse al documento `readme.md` principal.
