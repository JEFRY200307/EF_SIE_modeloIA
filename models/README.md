# Archivos de Modelos Entrenados

Este directorio contiene los modelos de Machine Learning entrenados y sus artefactos relacionados.

## Archivos Generados por el Pipeline:

- `best_model.pkl` - Mejor modelo seleccionado (Random Forest, XGBoost, etc.)
- `scalers.pkl` - StandardScaler/MinMaxScaler ajustados
- `encoders.pkl` - LabelEncoders para variables categóricas
- `deployment_info.json` - Metadatos del modelo y métricas

## Uso:

```python
import joblib

# Cargar modelo
model = joblib.load('models/best_model.pkl')

# Cargar scalers
scalers = joblib.load('models/scalers.pkl')

# Hacer predicciones
predictions = model.predict(X_test)
```

**Nota:** Los archivos .pkl están excluidos del control de versiones (.gitignore) por su tamaño.
