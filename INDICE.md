# 📖 ÍNDICE DE DOCUMENTACIÓN

## 🎯 ¿Por dónde empezar?

### 👤 Para Usuarios Nuevos
1. **Leer primero:** [`INICIO_RAPIDO.md`](INICIO_RAPIDO.md) ⚡ (5 minutos)
2. **Ejecutar:** `python main_pipeline.py`
3. **Explorar:** [`ejemplo_uso.py`](ejemplo_uso.py)

### 🔬 Para Científicos de Datos
1. **Arquitectura:** [`PROYECTO_ESTRUCTURA.md`](PROYECTO_ESTRUCTURA.md) 📐
2. **Metodología:** [`RESUMEN_EJECUTIVO.md`](RESUMEN_EJECUTIVO.md) 📊
3. **Notebooks:** [`notebooks/`](notebooks/)

### 💼 Para Stakeholders de Negocio
1. **Contexto:** [`readme.md`](readme.md) 📄 (documento original)
2. **Diagramas:** [`DIAGRAMA_VISUAL.md`](DIAGRAMA_VISUAL.md) 🎨
3. **ROI:** Ver sección "Métricas de Éxito" en `RESUMEN_EJECUTIVO.md`

---

## 📚 Catálogo de Documentos

| Documento | Propósito | Audiencia |
|-----------|-----------|-----------|
| [`INICIO_RAPIDO.md`](INICIO_RAPIDO.md) | Ejecutar el proyecto en 5 minutos | Todos ⭐⭐⭐ |
| [`readme.md`](readme.md) | Contexto del negocio y problema | Negocio |
| [`PROYECTO_ESTRUCTURA.md`](PROYECTO_ESTRUCTURA.md) | Arquitectura técnica completa | Técnico |
| [`RESUMEN_EJECUTIVO.md`](RESUMEN_EJECUTIVO.md) | Overview del proyecto | Todos |
| [`DIAGRAMA_VISUAL.md`](DIAGRAMA_VISUAL.md) | Diagramas de flujo ASCII | Todos |
| [`INSTRUCCIONES.md`](INSTRUCCIONES.md) | Guía detallada de ejecución | Usuario |
| [`ejemplo_uso.py`](ejemplo_uso.py) | Demo interactiva | Desarrollador |

---

## 🚀 Ejecución Rápida

```bash
# 1. Instalar
pip install -r requirements.txt

# 2. Ejecutar
python main_pipeline.py

# 3. Ver resultados
ls models/        # best_model.pkl generado
ls reports/       # model_comparison.csv
```

---

## 📁 Estructura del Proyecto

```
EF_modeloIA/
├── 📄 Documentación (9 archivos .md)
├── 📁 data/          # Datos (IoT + MDM)
├── 📁 notebooks/     # Jupyter (CRISP-DM)
├── 📁 src/           # Código fuente modular
├── 📁 models/        # Modelos entrenados
└── 📁 reports/       # Reportes y gráficos
```

---

## 🎓 Metodología: CRISP-DM

1. ✅ Business Understanding
2. ✅ Data Understanding
3. ✅ Data Preparation
4. ✅ Modeling (4 algoritmos)
5. ✅ Evaluation
6. ✅ Deployment

Ver [`RESUMEN_EJECUTIVO.md`](RESUMEN_EJECUTIVO.md) para detalles.

---

## 🏆 Objetivos del Modelo

- **Recall ≥ 90%** (minimizar fallas no detectadas)
- **F1-Score ≥ 85%**
- **ROC-AUC ≥ 0.90**

---

## 👥 Equipo

**Curso:** Sistemas Integrados Empresariales (GE703) - UNI  
**Cliente:** Shougang Hierro Perú S.A.A.  
**Grupo:** 4  

---

## 📧 Soporte

- **Errores de ejecución:** Ver `pipeline.log`
- **Dudas técnicas:** Consultar [`PROYECTO_ESTRUCTURA.md`](PROYECTO_ESTRUCTURA.md)
- **Troubleshooting:** Ver [`INSTRUCCIONES.md`](INSTRUCCIONES.md)

---

**🎉 Proyecto completo y listo para ejecución**

Última actualización: Diciembre 2025
