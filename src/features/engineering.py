"""
Módulo para ingeniería de características (Feature Engineering).
Crea variables derivadas para el modelo de predicción.

Autor: Grupo 4 - GE703 UNI
Proyecto: Predicción de Fallas Críticas - Shougang Hierro Perú
"""

import pandas as pd
import numpy as np
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FeatureEngineer:
    """Clase para crear features avanzados para el modelo ML"""
    
    def __init__(self, df: pd.DataFrame):
        """
        Inicializar FeatureEngineer
        
        Args:
            df: DataFrame integrado
        """
        self.df = df.copy()
        
    def create_rul_feature(self) -> pd.DataFrame:
        """
        Crear feature RUL (Remaining Useful Life)
        RUL = VidaUtilEstimada - horas_operacion
        
        Returns:
            DataFrame con feature RUL
        """
        logger.info("Creando feature: RUL (Remaining Useful Life)...")
        
        df = self.df.copy()
        
        # Buscar columnas relevantes
        vida_util_col = next((col for col in df.columns if 'VidaUtil' in col or 'vida_util' in col), None)
        horas_op_col = next((col for col in df.columns if 'horas_operacion' in col), None)
        
        if vida_util_col and horas_op_col:
            # Convertir vida útil a horas si está en días/meses
            df[vida_util_col] = pd.to_numeric(df[vida_util_col], errors='coerce')
            
            # Calcular RUL
            df['RUL'] = df[vida_util_col] - df[horas_op_col]
            df['RUL_pct'] = (df['RUL'] / df[vida_util_col]) * 100
            df['RUL_pct'] = df['RUL_pct'].clip(0, 100)  # Limitar entre 0-100%
            
            logger.info(f"✅ RUL creado. Media: {df['RUL'].mean():.2f} horas")
            logger.info(f"✅ RUL% creado. Media: {df['RUL_pct'].mean():.2f}%")
        else:
            logger.warning(f"⚠️ No se encontraron columnas para RUL. Vida útil: {vida_util_col}, Horas op: {horas_op_col}")
            df['RUL'] = 0
            df['RUL_pct'] = 100
        
        self.df = df
        return df
    
    def create_supply_chain_risk(self) -> pd.DataFrame:
        """
        Crear feature de riesgo de cadena de suministro
        Risk = LeadTime * (1 - OTIF/100)
        
        Returns:
            DataFrame con feature de riesgo
        """
        logger.info("Creando feature: Supply Chain Risk...")
        
        df = self.df.copy()
        
        leadtime_col = next((col for col in df.columns if 'LeadTime' in col), None)
        otif_col = next((col for col in df.columns if 'OTIF' in col), None)
        
        if leadtime_col and otif_col:
            df[leadtime_col] = pd.to_numeric(df[leadtime_col], errors='coerce')
            df[otif_col] = pd.to_numeric(df[otif_col], errors='coerce')
            
            df['supply_chain_risk'] = df[leadtime_col] * (1 - df[otif_col] / 100)
            df['high_leadtime'] = (df[leadtime_col] > 30).astype(int)
            
            logger.info(f"✅ Supply Chain Risk creado. Media: {df['supply_chain_risk'].mean():.2f}")
        else:
            logger.warning(f"⚠️ No se encontraron columnas para Supply Chain Risk")
            df['supply_chain_risk'] = 0
            df['high_leadtime'] = 0
        
        self.df = df
        return df
    
    def create_temperature_features(self) -> pd.DataFrame:
        """
        Crear features basados en temperatura
        
        Returns:
            DataFrame con features de temperatura
        """
        logger.info("Creando features de temperatura...")
        
        df = self.df.copy()
        
        temp_col = next((col for col in df.columns if 'temp' in col.lower()), None)
        
        if temp_col:
            # Rangos de operación normal: 80-100°C
            TEMP_NORMAL_MIN = 80
            TEMP_NORMAL_MAX = 100
            
            df['temp_deviation'] = df[temp_col] - TEMP_NORMAL_MAX
            df['temp_critical'] = (df[temp_col] > 110).astype(int)
            df['temp_normal'] = ((df[temp_col] >= TEMP_NORMAL_MIN) & (df[temp_col] <= TEMP_NORMAL_MAX)).astype(int)
            
            logger.info(f"✅ Features de temperatura creados")
        else:
            logger.warning(f"⚠️ No se encontró columna de temperatura")
            df['temp_deviation'] = 0
            df['temp_critical'] = 0
            df['temp_normal'] = 1
        
        self.df = df
        return df
    
    def create_vibration_features(self) -> pd.DataFrame:
        """
        Crear features basados en vibración
        
        Returns:
            DataFrame con features de vibración
        """
        logger.info("Creando features de vibración...")
        
        df = self.df.copy()
        
        vib_col = next((col for col in df.columns if 'vibr' in col.lower()), None)
        
        if vib_col:
            # Umbrales de vibración (mm/s)
            df['vibration_severity'] = pd.cut(
                df[vib_col],
                bins=[0, 4, 7, 10, np.inf],
                labels=['Normal', 'Moderada', 'Alta', 'Crítica']
            )
            
            df['vibration_critical'] = (df[vib_col] > 8.0).astype(int)
            
            logger.info(f"✅ Features de vibración creados")
        else:
            logger.warning(f"⚠️ No se encontró columna de vibración")
            df['vibration_severity'] = 'Normal'
            df['vibration_critical'] = 0
        
        self.df = df
        return df
    
    def create_target_variable(self) -> pd.DataFrame:
        """
        Crear variable objetivo (falla_critica) basada en reglas de negocio
        
        IMPORTANTE: Si 'falla_critica' ya existe (datos sintéticos), NO la sobrescribe
        
        Criterios:
        - Temperatura > 110°C sostenida
        - Vibración > 8.0 mm/s
        - RUL% < 5%
        
        Returns:
            DataFrame con variable objetivo
        """
        logger.info("Creando variable objetivo: falla_critica...")
        
        df = self.df.copy()
        
        # CLAVE: Si ya existe 'falla_critica', mantenerla (datos sintéticos)
        if 'falla_critica' in df.columns:
            logger.info("⚠️ Variable 'falla_critica' ya existe. Manteniendo etiquetas existentes.")
            failure_rate = df['falla_critica'].mean() * 100
            logger.info(f"✅ Variable objetivo creada. Tasa de falla: {failure_rate:.2f}%")
            logger.info(f"   - Fallas: {df['falla_critica'].sum()}")
            logger.info(f"   - Normales: {(~df['falla_critica'].astype(bool)).sum()}")
            self.df = df
            return df
        
        # Solo crear si no existe (datos reales)
        # Condiciones de falla
        cond_temp = df.get('temp_critical', 0) == 1
        cond_vibration = df.get('vibration_critical', 0) == 1
        cond_rul = df.get('RUL_pct', 100) < 5
        
        # Falla crítica si cumple AL MENOS UNA condición
        df['falla_critica'] = ((cond_temp) | (cond_vibration) | (cond_rul)).astype(int)
        
        failure_rate = df['falla_critica'].mean() * 100
        logger.info(f"✅ Variable objetivo creada. Tasa de falla: {failure_rate:.2f}%")
        logger.info(f"   - Fallas: {df['falla_critica'].sum()}")
        logger.info(f"   - Normales: {(~df['falla_critica'].astype(bool)).sum()}")
        
        self.df = df
        return df
    
    def create_all_features(self) -> pd.DataFrame:
        """
        Crear todos los features
        
        Returns:
            DataFrame con todos los features
        """
        logger.info("="*70)
        logger.info("INICIANDO FEATURE ENGINEERING")
        logger.info("="*70)
        
        self.create_rul_feature()
        self.create_supply_chain_risk()
        self.create_temperature_features()
        self.create_vibration_features()
        self.create_target_variable()
        
        logger.info("="*70)
        logger.info(f"✅ FEATURE ENGINEERING COMPLETADO")
        logger.info(f"   Total de columnas: {len(self.df.columns)}")
        logger.info("="*70)
        
        return self.df
    
    def get_feature_list(self) -> dict:
        """
        Obtener lista de features creados
        
        Returns:
            Diccionario con categorías de features
        """
        features = {
            'RUL': ['RUL', 'RUL_pct'],
            'Supply_Chain': ['supply_chain_risk', 'high_leadtime'],
            'Temperature': ['temp_deviation', 'temp_critical', 'temp_normal'],
            'Vibration': ['vibration_severity', 'vibration_critical'],
            'Target': ['falla_critica']
        }
        
        return features


if __name__ == "__main__":
    # Ejemplo de uso
    from load_data import DataLoader
    from integrate_mdm import MDMIntegrator
    
    # Cargar datos
    loader = DataLoader(data_dir="../../data")
    data = loader.load_all_data()
    
    # Integrar
    integrator = MDMIntegrator(
        df_iot=data['iot'],
        df_materiales=data['materiales'],
        df_proveedores=data['proveedores']
    )
    df_integrated = integrator.integrate_datasets()
    
    # Feature Engineering
    engineer = FeatureEngineer(df_integrated)
    df_features = engineer.create_all_features()
    
    print("\n" + "="*70)
    print("FEATURES CREADOS")
    print("="*70)
    feature_list = engineer.get_feature_list()
    for category, features in feature_list.items():
        print(f"\n{category}:")
        for feat in features:
            if feat in df_features.columns:
                print(f"  ✅ {feat}")
            else:
                print(f"  ❌ {feat}")
