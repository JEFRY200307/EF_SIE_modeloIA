"""
Módulo para realizar predicciones con el modelo entrenado.
Incluye lógica de negocio para alertas y validación SCTR.

Autor: Grupo 4 - GE703 UNI
Proyecto: Predicción de Fallas Críticas - Shougang Hierro Perú
"""

import pandas as pd
import numpy as np
import joblib
import logging
from datetime import datetime
from typing import Dict, List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FailurePredictionSystem:
    """Sistema de predicción de fallas con lógica de negocio integrada"""
    
    def __init__(self, model_path: str = 'models/best_model.pkl', 
                 scaler_path: str = 'models/scalers.pkl'):
        """
        Inicializar sistema de predicción
        
        Args:
            model_path: Ruta del modelo entrenado
            scaler_path: Ruta del scaler
        """
        logger.info("Cargando modelo y preprocessors...")
        
        try:
            self.model = joblib.load(model_path)
            self.scalers = joblib.load(scaler_path)
            logger.info("✅ Modelo y scalers cargados correctamente")
        except FileNotFoundError as e:
            logger.error(f"❌ Error cargando archivos: {e}")
            raise
    
    def predict_failure_probability(self, X: pd.DataFrame) -> np.ndarray:
        """
        Predecir probabilidad de falla
        
        Args:
            X: DataFrame con features (ya preprocesados)
            
        Returns:
            Array con probabilidades de falla
        """
        if hasattr(self.model, 'predict_proba'):
            probas = self.model.predict_proba(X)[:, 1]
        else:
            # Si el modelo no tiene predict_proba, usar predict
            probas = self.model.predict(X).astype(float)
        
        return probas
    
    def classify_alert_level(self, probability: float, lead_time_days: int = None, 
                            otif_pct: float = None) -> str:
        """
        Clasificar nivel de alerta según probabilidad y factores de cadena de suministro
        
        Args:
            probability: Probabilidad de falla (0-1)
            lead_time_days: Tiempo de entrega del proveedor (días)
            otif_pct: Porcentaje OTIF del proveedor
            
        Returns:
            Nivel de alerta: 'NORMAL', 'ALERTA', 'CRÍTICA'
        """
        # Regla base: probabilidad de falla
        if probability < 0.3:
            base_level = 'NORMAL'
        elif probability < 0.7:
            base_level = 'ALERTA'
        else:
            base_level = 'CRÍTICA'
        
        # Escalamiento por riesgo de cadena de suministro
        if lead_time_days and lead_time_days > 30 and probability >= 0.5:
            return 'CRÍTICA'  # Escalar a crítica por riesgo de desabastecimiento
        
        if otif_pct and otif_pct < 80 and probability >= 0.5:
            # Proveedor no confiable + probabilidad media = escalar
            if base_level == 'ALERTA':
                return 'CRÍTICA'
        
        return base_level
    
    def validate_sctr_compliance(self, provider_data: Dict) -> bool:
        """
        Validar cumplimiento SCTR según reglas de negocio
        
        Args:
            provider_data: Diccionario con datos del proveedor
                - ingreso_a_mina: bool
                - sctr: bool
                - sctr_vencimiento: datetime
                
        Returns:
            True si cumple, False si no cumple
        """
        if not provider_data.get('ingreso_a_mina', False):
            return True  # No requiere SCTR si no ingresa
        
        has_sctr = provider_data.get('sctr', False)
        sctr_date = provider_data.get('sctr_vencimiento')
        
        if not has_sctr:
            return False
        
        if sctr_date and isinstance(sctr_date, datetime):
            is_valid = sctr_date >= datetime.now()
            return is_valid
        
        return False
    
    def generate_maintenance_recommendation(self, truck_id: str, probability: float, 
                                           alert_level: str, 
                                           features: Dict = None) -> Dict:
        """
        Generar recomendación de mantenimiento
        
        Args:
            truck_id: ID del camión
            probability: Probabilidad de falla
            alert_level: Nivel de alerta
            features: Diccionario con features relevantes
            
        Returns:
            Diccionario con recomendación
        """
        recommendation = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'truck_id': truck_id,
            'failure_probability': round(probability, 4),
            'alert_level': alert_level,
            'requires_action': alert_level in ['ALERTA', 'CRÍTICA'],
            'priority': {
                'NORMAL': 'Baja',
                'ALERTA': 'Media',
                'CRÍTICA': 'Alta'
            }[alert_level]
        }
        
        # Acciones recomendadas
        if alert_level == 'CRÍTICA':
            recommendation['actions'] = [
                'Suspender operación inmediatamente',
                'Realizar inspección mecánica urgente',
                'Verificar disponibilidad de repuestos críticos',
                'Asignar técnico especializado'
            ]
        elif alert_level == 'ALERTA':
            recommendation['actions'] = [
                'Programar mantenimiento preventivo en próximas 24-48h',
                'Monitorear telemetría cada 2 horas',
                'Preparar repuestos probables'
            ]
        else:
            recommendation['actions'] = [
                'Continuar monitoreo normal',
                'Revisión en próximo mantenimiento programado'
            ]
        
        # Agregar diagnóstico basado en features
        if features:
            diagnosis = []
            
            if features.get('temp_motor_avg', 0) > 105:
                diagnosis.append(f"Temperatura elevada: {features['temp_motor_avg']:.1f}°C")
            
            if features.get('vibracion_eje', 0) > 7:
                diagnosis.append(f"Vibración alta: {features['vibracion_eje']:.1f} mm/s")
            
            if features.get('RUL_pct', 100) < 10:
                diagnosis.append(f"Vida útil baja: {features['RUL_pct']:.1f}%")
            
            recommendation['diagnosis'] = diagnosis if diagnosis else ['Sin anomalías detectadas']
        
        return recommendation
    
    def batch_predict_fleet(self, df_fleet: pd.DataFrame) -> pd.DataFrame:
        """
        Predecir fallas para toda la flota
        
        Args:
            df_fleet: DataFrame con datos de la flota
            
        Returns:
            DataFrame con predicciones y recomendaciones
        """
        logger.info(f"Procesando {len(df_fleet)} camiones...")
        
        # Preparar features (asumiendo que ya están preprocesados)
        X = df_fleet.select_dtypes(include=[np.number])
        
        # Predecir
        probabilities = self.predict_failure_probability(X)
        
        # Agregar resultados
        df_results = df_fleet.copy()
        df_results['failure_probability'] = probabilities
        df_results['failure_prediction'] = (probabilities >= 0.5).astype(int)
        
        # Clasificar alertas
        df_results['alert_level'] = df_results.apply(
            lambda row: self.classify_alert_level(
                row['failure_probability'],
                lead_time_days=row.get('LeadTimePromedioDias'),
                otif_pct=row.get('OTIF_12m_Porc')
            ),
            axis=1
        )
        
        logger.info(f"✅ Predicciones completadas")
        logger.info(f"   - NORMAL: {(df_results['alert_level'] == 'NORMAL').sum()}")
        logger.info(f"   - ALERTA: {(df_results['alert_level'] == 'ALERTA').sum()}")
        logger.info(f"   - CRÍTICA: {(df_results['alert_level'] == 'CRÍTICA').sum()}")
        
        return df_results


def predict_single_truck_demo():
    """Demostración de predicción para un camión"""
    
    # Datos de ejemplo (simular lectura de sensor)
    truck_data = {
        'id_camion': 'C-790',
        'temp_motor_avg': 115.5,  # Temperatura alta
        'vibracion_eje': 9.2,      # Vibración crítica
        'horas_operacion': 21500,
        'RUL': 500,
        'RUL_pct': 2.3,            # Vida útil muy baja
        'LeadTimePromedioDias': 35,
        'OTIF_12m_Porc': 78.5
    }
    
    # Cargar sistema
    system = FailurePredictionSystem()
    
    # Predecir (simplificado - en producción usar features completos)
    X_demo = pd.DataFrame([truck_data]).select_dtypes(include=[np.number])
    probability = system.predict_failure_probability(X_demo)[0]
    
    # Clasificar alerta
    alert_level = system.classify_alert_level(
        probability,
        lead_time_days=truck_data['LeadTimePromedioDias'],
        otif_pct=truck_data['OTIF_12m_Porc']
    )
    
    # Generar recomendación
    recommendation = system.generate_maintenance_recommendation(
        truck_id=truck_data['id_camion'],
        probability=probability,
        alert_level=alert_level,
        features=truck_data
    )
    
    # Imprimir resultados
    print("\n" + "="*70)
    print("RESULTADO DE PREDICCIÓN")
    print("="*70)
    print(f"Camión: {recommendation['truck_id']}")
    print(f"Probabilidad de Falla: {recommendation['failure_probability']*100:.2f}%")
    print(f"Nivel de Alerta: {recommendation['alert_level']}")
    print(f"Prioridad: {recommendation['priority']}")
    print(f"\nDiagnóstico:")
    for item in recommendation['diagnosis']:
        print(f"  - {item}")
    print(f"\nAcciones Recomendadas:")
    for action in recommendation['actions']:
        print(f"  ✓ {action}")
    print("="*70)


if __name__ == "__main__":
    # Ejecutar demostración
    try:
        predict_single_truck_demo()
    except Exception as e:
        logger.error(f"Error en demostración: {e}")
        logger.info("Ejecuta main_pipeline.py primero para entrenar el modelo")
