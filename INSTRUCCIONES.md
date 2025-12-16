# GUÍA DE EJECUCIÓN - Proyecto de Predicción de Fallas Críticas

## 🚀 Inicio Rápido

### 1. Instalación de Dependencias

```bash
# Crear entorno virtual (recomendado)
python -m venv venv

# Activar entorno virtual
# Windows (Git Bash):
source venv/Scripts/activate

# Instalar dependencias
pip install -r requirements.txt
```

### 2. Verificar Estructura de Datos

Asegúrate de tener estos archivos en la carpeta `data/`:
- `datos_transaccionales_iot.csv`
- `MAESTRO_MATERIALES_SHOUGANG.xlsx`
- `MAESTRO_PROVEEDORES_SHOUGANG.xlsx`

### 3. Ejecutar Pipeline Completo

```bash
# Opción 1: Ejecución rápida (sin hyperparameter tuning)
python main_pipeline.py

# Opción 2: Ejecución con tuning (más lento pero mejores resultados)
# Editar main_pipeline.py línea final: tune_hyperparams=True
```

### 4. Revisar Resultados

Después de la ejecución, revisa:
- `reports/model_comparison.csv` - Comparación de modelos
- `models/best_model.pkl` - Mejor modelo entrenado
- `models/deployment_info.json` - Métricas y metadata
- `pipeline.log` - Log detallado de ejecución

---

## 📓 Uso de Notebooks (Alternativa Interactiva)

Para exploración paso a paso, ejecuta los notebooks en orden:

```bash
jupyter notebook
```

Luego abre secuencialmente:
1. `notebooks/01_business_understanding.ipynb`
2. `notebooks/02_data_exploration.ipynb`
3. `notebooks/03_data_preparation.ipynb`
4. `notebooks/04_modeling.ipynb`
5. `notebooks/05_evaluation.ipynb`
6. `notebooks/06_deployment_demo.ipynb`

---

## 🔮 Hacer Predicciones

```python
from src.models.predict import FailurePredictionSystem

# Cargar sistema de predicción
system = FailurePredictionSystem(
    model_path='models/best_model.pkl',
    scaler_path='models/scalers.pkl'
)

# Predecir para un camión
import pandas as pd
truck_data = pd.DataFrame([{
    'temp_motor_avg': 112.5,
    'vibracion_eje': 8.5,
    'horas_operacion': 22000,
    'RUL_pct': 3.2
    # ... otros features
}])

probability = system.predict_failure_probability(truck_data)
alert_level = system.classify_alert_level(probability[0])

print(f"Probabilidad de falla: {probability[0]*100:.2f}%")
print(f"Nivel de alerta: {alert_level}")
```

---

## 📊 Estructura del Proyecto

```
EF_modeloIA/
├── data/                    # Datos originales
├── notebooks/               # Notebooks interactivos (CRISP-DM)
├── src/                     # Código fuente modular
│   ├── data/               # Carga e integración
│   ├── features/           # Feature engineering
│   └── models/             # Entrenamiento y predicción
├── models/                  # Modelos entrenados (generados)
├── reports/                 # Reportes y gráficos (generados)
├── main_pipeline.py         # Script principal
├── requirements.txt         # Dependencias
├── PROYECTO_ESTRUCTURA.md   # Documentación técnica
└── readme.md               # Contexto del negocio
```

---

## ⚠️ Solución de Problemas

### Error: "No module named 'openpyxl'"
```bash
pip install openpyxl
```

### Error: "FileNotFoundError: datos_transaccionales_iot.csv"
Verifica que los archivos estén en `data/` y no en subdirectorios.

### Error al importar módulos propios
```bash
# Desde la raíz del proyecto:
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"  # Linux/Mac
set PYTHONPATH=%PYTHONPATH%;%CD%\src          # Windows CMD
```

---

## 📈 Métricas Objetivo

El modelo busca cumplir:
- ✅ **Recall ≥ 90%** (minimizar fallas no detectadas)
- ✅ **F1-Score ≥ 85%**
- ✅ **ROC-AUC ≥ 0.90**

---

## 👥 Equipo

**Curso:** Sistemas Integrados Empresariales (GE703) - UNI  
**Cliente:** Shougang Hierro Perú S.A.A.  
**Grupo:** 4  

---

## 📧 Soporte

Para preguntas sobre el proyecto, consultar:
- `PROYECTO_ESTRUCTURA.md` - Arquitectura detallada
- `readme.md` - Contexto del negocio
- `pipeline.log` - Debugging de ejecución
