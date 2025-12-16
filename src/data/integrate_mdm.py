"""
Módulo para integración de datos IoT con Maestros (MDM v3).
Realiza JOINs y validaciones de integridad referencial.

Autor: Grupo 4 - GE703 UNI
Proyecto: Predicción de Fallas Críticas - Shougang Hierro Perú
"""

import pandas as pd
import numpy as np
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MDMIntegrator:
    """Clase para integrar datos IoT con Maestros de Datos (MDM v3)"""
    
    def __init__(self, df_iot: pd.DataFrame, df_materiales: pd.DataFrame, df_proveedores: pd.DataFrame):
        """
        Inicializar integrador MDM
        
        Args:
            df_iot: DataFrame con datos de IoT
            df_materiales: DataFrame con Maestro de Materiales
            df_proveedores: DataFrame con Maestro de Proveedores
        """
        self.df_iot = df_iot.copy()
        self.df_materiales = df_materiales.copy()
        self.df_proveedores = df_proveedores.copy()
        
    def filter_active_materials(self) -> pd.DataFrame:
        """
        Filtrar solo materiales activos según MDM v3
        
        Returns:
            DataFrame con materiales activos
        """
        logger.info("Filtrando materiales activos...")
        
        if 'Estado' in self.df_materiales.columns:
            df_filtered = self.df_materiales[self.df_materiales['Estado'] == 'Activo'].copy()
            logger.info(f"✅ Materiales activos: {len(df_filtered)} de {len(self.df_materiales)}")
        else:
            logger.warning("⚠️ Columna 'Estado' no encontrada. Usando todos los materiales.")
            df_filtered = self.df_materiales.copy()
        
        return df_filtered
    
    def validate_sctr_compliance(self) -> pd.DataFrame:
        """
        Validar cumplimiento de SCTR para proveedores que ingresan a mina
        
        Returns:
            DataFrame con validación SCTR
        """
        logger.info("Validando cumplimiento SCTR...")
        
        df_prov = self.df_proveedores.copy()
        
        # Verificar columnas necesarias
        required_cols = ['SCTR', 'SCTR_Vencimiento', 'IngresoAMina']
        missing_cols = [col for col in required_cols if col not in df_prov.columns]
        
        if missing_cols:
            logger.warning(f"⚠️ Columnas faltantes: {missing_cols}. Saltando validación SCTR.")
            df_prov['sctr_valido'] = True
            return df_prov
        
        # Validación: Si ingresa a mina, debe tener SCTR vigente
        today = pd.Timestamp(datetime.now())
        
        df_prov['sctr_valido'] = np.where(
            df_prov['IngresoAMina'] == 'Sí',
            (df_prov['SCTR'] == 'Sí') & (pd.to_datetime(df_prov['SCTR_Vencimiento']) >= today),
            True  # Si no ingresa a mina, no requiere validación
        )
        
        non_compliant = (~df_prov['sctr_valido']).sum()
        logger.info(f"✅ Proveedores sin cumplimiento SCTR: {non_compliant}")
        
        return df_prov
    
    def integrate_datasets(self) -> pd.DataFrame:
        """
        Integrar las 3 fuentes de datos con validaciones de integridad
        
        Returns:
            DataFrame integrado
        """
        logger.info("="*70)
        logger.info("INICIANDO INTEGRACIÓN DE DATOS")
        logger.info("="*70)
        
        # Paso 1: Filtrar materiales activos
        df_mat_active = self.filter_active_materials()
        
        # Paso 2: Validar SCTR en proveedores
        df_prov_validated = self.validate_sctr_compliance()
        
        # Paso 3: Simular asignación de repuestos a camiones (lógica de negocio)
        # En producción, esto vendría del historial de mantenimiento
        logger.info("Asignando materiales a camiones...")
        
        # Agrupar IoT por camión (última lectura)
        df_iot_agg = self.df_iot.groupby('id_camion').agg({
            'temp_motor': 'mean',
            'nivel_vibracion': 'max',
            'horas_operacion': 'max',
            'timestamp': 'max'
        }).reset_index()
        
        df_iot_agg.columns = ['id_camion', 'temp_motor_avg', 'vibracion_eje', 'horas_operacion', 'ultima_lectura']
        
        # Simular asignación aleatoria de repuestos (en producción, usar historial real)
        np.random.seed(42)
        if 'MaterialID' in df_mat_active.columns:
            df_iot_agg['id_ultimo_repuesto'] = np.random.choice(
                df_mat_active['MaterialID'].values, 
                size=len(df_iot_agg)
            )
        else:
            logger.warning("⚠️ Columna 'MaterialID' no encontrada en Maestro de Materiales")
            df_iot_agg['id_ultimo_repuesto'] = 'M0001'
        
        # Paso 4: JOIN IoT + Materiales
        logger.info("Realizando JOIN: IoT + Materiales...")
        df_merged = df_iot_agg.merge(
            df_mat_active,
            left_on='id_ultimo_repuesto',
            right_on='MaterialID' if 'MaterialID' in df_mat_active.columns else df_mat_active.columns[0],
            how='left'
        )
        
        # Paso 5: JOIN con Proveedores
        logger.info("Realizando JOIN: (IoT + Materiales) + Proveedores...")
        
        # Identificar columnas de enlace
        prov_key = 'RUC' if 'RUC' in df_prov_validated.columns else df_prov_validated.columns[0]
        mat_key = 'ProveedorRUC' if 'ProveedorRUC' in df_merged.columns else None
        
        if mat_key:
            df_integrated = df_merged.merge(
                df_prov_validated,
                left_on=mat_key,
                right_on=prov_key,
                how='left',
                suffixes=('', '_prov')
            )
        else:
            logger.warning("⚠️ No se encontró columna de enlace con proveedores")
            df_integrated = df_merged
        
        logger.info("="*70)
        logger.info(f"✅ INTEGRACIÓN COMPLETADA: {len(df_integrated)} registros")
        logger.info("="*70)
        
        return df_integrated
    
    def create_feature_summary(self, df_integrated: pd.DataFrame) -> dict:
        """
        Crear resumen de features integrados
        
        Args:
            df_integrated: DataFrame integrado
            
        Returns:
            Diccionario con resumen
        """
        summary = {
            'total_registros': len(df_integrated),
            'camiones_unicos': df_integrated['id_camion'].nunique() if 'id_camion' in df_integrated.columns else 0,
            'columnas': list(df_integrated.columns),
            'valores_nulos': df_integrated.isnull().sum().to_dict(),
            'tipos_datos': df_integrated.dtypes.to_dict()
        }
        
        return summary


if __name__ == "__main__":
    # Ejemplo de uso
    from load_data import DataLoader
    
    loader = DataLoader(data_dir="../../data")
    data = loader.load_all_data()
    
    integrator = MDMIntegrator(
        df_iot=data['iot'],
        df_materiales=data['materiales'],
        df_proveedores=data['proveedores']
    )
    
    df_integrated = integrator.integrate_datasets()
    summary = integrator.create_feature_summary(df_integrated)
    
    print("\n" + "="*70)
    print("RESUMEN DE INTEGRACIÓN")
    print("="*70)
    print(f"Total de registros: {summary['total_registros']}")
    print(f"Camiones únicos: {summary['camiones_unicos']}")
    print(f"\nColumnas ({len(summary['columnas'])}):")
    for col in summary['columnas'][:10]:  # Mostrar primeras 10
        print(f"  - {col}")
