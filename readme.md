# Modelo BA/IA: Predicción de Fallas Críticas en Flota de Acarreo - Shougang Hierro Perú

## 1. Resumen Ejecutivo
Este proyecto implementa un modelo de **Machine Learning (Aprendizaje Supervisado)** tipo **Clasificación**, integrado en el proceso Core de Extracción de Mineral. El objetivo es predecir la probabilidad de falla mecánica en los camiones de acarreo (Komatsu/Caterpillar) antes de iniciar el turno.

El modelo permite transformar el proceso de un enfoque *reactivo* (reparar cuando falla) a uno *predictivo*, modificando el flujo del proceso TO-BE mediante una compuerta de decisión automatizada.

* **Curso:** Sistemas Integrados Empresariales (GE703) - UNI
* **Empresa:** Shougang Hierro Perú S.A.A.
* **Grupo:** 4

---

## 2. Definición del Problema de Negocio
En el análisis AS-IS (PC2), se identificó como riesgo crítico la **"Avería de camión durante el transporte"**, lo cual interrumpe el flujo continuo hacia la chancadora y genera costos elevados por paradas no planificadas.

* **Dolor:** La indisponibilidad mecánica imprevista afecta el cumplimiento de la meta de 19.84 millones de toneladas anuales
* **Impacto Financiero:** Una parada no planificada incrementa el Costo de Mantenimiento y reduce el `OTIF` de entrega a planta.
* **Integración con Maestros:** Las fallas recurrentes suelen estar asociadas a la vida útil de componentes críticos (Motores, Filtros, Neumáticos) gestionados en el **Maestro de Materiales**.
---

## 3. Estructura del Dataset y MDM v3
El dataset se ha construido asegurando la **integridad referencial** con el MDM v3 presentado en el Examen Parcial. Se generaron 500 registros sintéticos (cumpliendo el requisito de >500 registros).

### 3.1. Fuentes de Datos
La arquitectura de información del modelo sigue un enfoque **Data-Centric**, orquestando tres fuentes de verdad (*Single Source of Truth*) para garantizar que cada predicción de falla esté contextualizada con la realidad logística, técnica y normativa de la operación minera.

A continuación, se detalla la estructura de variables críticas por fuente, validadas contra el Diccionario de Datos del proyecto:

**1. Datos Transaccionales (IoT & Telemetría)**

**Fuente:** ECU (*Electronic Control Unit*) de flotas Komatsu/Caterpillar (Simulación de Streaming).
* **Función:** Ingesta de *streaming* operativo en tiempo real.
* **Variables de Entrada (Features):**
    * `temp_motor` (°C): Indicador térmico de operación.
    * `nivel_vibracion` (mm/s): Detección de fatiga en materiales.
    * `horas_operacion`: Horómetro acumulado para cálculo de desgaste.

**2. Maestro de Materiales (`MAESTRO_MATERIALES_SHOUGANG.xlsx`)**

**Fuente:** Hoja "Maestros" del MDM v3.
* **Función:** Provee la taxonomía técnica para aislar componentes críticos y definir los umbrales de vida útil teórica.
***Campo Clave (Primary Key):** `MaterialID` (Integridad referencial).
* **Variables Críticas Seleccionadas:**
    * **`SubTipoMaterial` (Categorización):** Variable fundamental para la segmentación del algoritmo. Permite al modelo distinguir patrones de falla entre un "Motor" (crítico/estocástico) y un "Filtro" (desgaste lineal).
    * **`VidaUtilEstimada` (Línea Base):** Dato numérico (días/meses) que sirve como *baseline*. La IA compara las `horas_operacion` actuales vs. este campo para calcular el **RUL** (*Remaining Useful Life*).
    * **`Estado` (Calidad de Dato):** Filtro de pre-procesamiento. Se procesan estrictamente registros con valor **"Activo"** para evitar sugerir repuestos obsoletos.

**3. Maestro de Proveedores (`MAESTRO_PROVEEDORES_SHOUGANG.xlsx`)**

**Fuente:** Hoja "Maestros" del MDM v3.
* **Función:** Introduce variables de **Riesgo de Cadena de Suministro** y **Compliance** (Cumplimiento). El modelo pondera la severidad de la alerta no solo por la probabilidad de falla mecánica, sino por la capacidad logística de respuesta.
* **Campo de Enlace:** `RUC` (Se vincula con el campo `ProveedorRUC` del Maestro de Materiales).
* **Variables Críticas de Negocio:**
    * **`LeadTimePromedioDias` (Riesgo Logístico):** Factor de ponderación crítico.
        * *Lógica de Negocio:* Si el modelo predice una falla inminente y el proveedor asignado tiene un *Lead Time* alto (ej. >30 días), la alerta escala automáticamente a prioridad **"CRÍTICA"** por riesgo de desabastecimiento.
    * **`OTIF_12m_Porc` (Confiabilidad):** Porcentaje de entregas a tiempo (*On Time In Full*)[cite: 293].
        * *Uso:* Se utiliza como *score* de penalización. Un proveedor con bajo OTIF aumenta el perfil de riesgo de la operación de mantenimiento.
    * **`SCTR` y `SCTR_Vencimiento` (Restricción Dura / Hard Constraint):**
        * *Regla de Seguridad:* Si el campo `IngresoAMina` es "Sí" [cite_start], el algoritmo valida que `SCTR` sea "Sí" y que `SCTR_Vencimiento` sea mayor a la fecha actual (`>= HOY`).
        * *Acción:* Si la validación falla, el modelo **bloquea** la generación de la Orden de Trabajo externa, forzando una intervención manual para asegurar el cumplimiento normativo.

### 3.2. Diccionario de Variables (Features)
La siguiente tabla detalla las variables de entrada (`X`) y la variable objetivo (`y`), mapeadas a los archivos subidos:

| Variable | Tipo | Origen de Datos | Descripción Técnica |
| :--- | :--- | :--- | :--- |
| `id_camion` | Categórica | Activos Fijos | Identificador único de la unidad (ej. C-785, C-790). |
| `horas_operacion` | Numérica | Sensor | Horas acumuladas desde el último mantenimiento preventivo. |
| `temp_motor_avg` | Numérica | Sensor | Temperatura promedio (°C) de las últimas 24 horas. |
| `vibracion_eje` | Numérica | Sensor | Nivel de vibración (mm/s). Valores altos indican desgaste. |
| **`id_ultimo_repuesto`**| **Categórica** | **MDM Materiales** | **Referencia a `MaterialID`. Ej: `M2012` (Motor) o `M2011` (Filtro).** |
| `vida_util_teorica` | Numérica | MDM Materiales | Vida útil estimada del repuesto instalado según ficha técnica. |
| `dias_stock_prov` | Numérica | MDM Proveedores | Tiempo estimado de reposición basado en histórico del proveedor. |
| **`falla_critica`** | **Target (Binary)**| **Histórico** | **1: Falla inminente (<24h) / 0: Operación normal.** |
---
