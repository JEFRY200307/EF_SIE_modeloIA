"""
Módulo para carga de datos desde diferentes fuentes.
Soporta CSV y Excel (MDM v3).

Autor: Grupo 4 - GE703 UNI
Proyecto: Predicción de Fallas Críticas - Shougang Hierro Perú
"""

import pandas as pd
import numpy as np
from pathlib import Path
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataLoader:
    """Clase para cargar datos de IoT y Maestros (MDM v3)"""
    
    def __init__(self, data_dir: str = "../data"):
        """
        Inicializar DataLoader
        
        Args:
            data_dir: Directorio donde se encuentran los archivos de datos
        """
        self.data_dir = Path(data_dir)
        if not self.data_dir.exists():
            raise FileNotFoundError(f"Directorio no encontrado: {self.data_dir}")
    
    def load_iot_data(self, filename: str = "datos_transaccionales_iot.csv") -> pd.DataFrame:
        """
        Cargar datos transaccionales de sensores IoT
        
        Args:
            filename: Nombre del archivo CSV
            
        Returns:
            DataFrame con datos de IoT
        """
        filepath = self.data_dir / filename
        logger.info(f"Cargando datos IoT desde: {filepath}")
        
        df = pd.read_csv(filepath, parse_dates=['timestamp'])
        logger.info(f"✅ Datos IoT cargados: {df.shape[0]} registros, {df.shape[1]} columnas")
        
        return df
    
    def load_maestro_materiales(self, filename: str = "MAESTRO_MATERIALES_SHOUGANG.xlsx") -> pd.DataFrame:
        """
        Cargar Maestro de Materiales (MDM v3)
        
        Args:
            filename: Nombre del archivo Excel
            
        Returns:
            DataFrame con maestro de materiales
        """
        filepath = self.data_dir / filename
        logger.info(f"Cargando Maestro de Materiales desde: {filepath}")
        
        # Leer primera hoja (datos crudos)
        df = pd.read_excel(filepath, sheet_name=0)
        logger.info(f"✅ Maestro de Materiales cargado: {df.shape[0]} registros, {df.shape[1]} columnas")
        
        return df
    
    def load_maestro_proveedores(self, filename: str = "MAESTRO_PROVEEDORES_SHOUGANG.xlsx") -> pd.DataFrame:
        """
        Cargar Maestro de Proveedores (MDM v3)
        
        Args:
            filename: Nombre del archivo Excel
            
        Returns:
            DataFrame con maestro de proveedores
        """
        filepath = self.data_dir / filename
        logger.info(f"Cargando Maestro de Proveedores desde: {filepath}")
        
        # Leer primera hoja (datos crudos)
        df = pd.read_excel(filepath, sheet_name=0)
        logger.info(f"✅ Maestro de Proveedores cargado: {df.shape[0]} registros, {df.shape[1]} columnas")
        
        return df
    
    def load_all_data(self) -> dict:
        """
        Cargar todas las fuentes de datos
        
        Returns:
            Diccionario con DataFrames de IoT, Materiales y Proveedores
        """
        logger.info("="*70)
        logger.info("INICIANDO CARGA DE TODOS LOS DATOS")
        logger.info("="*70)
        
        data = {
            'iot': self.load_iot_data(),
            'materiales': self.load_maestro_materiales(),
            'proveedores': self.load_maestro_proveedores()
        }
        
        logger.info("="*70)
        logger.info("✅ TODOS LOS DATOS CARGADOS EXITOSAMENTE")
        logger.info("="*70)
        
        return data


def validate_data_integrity(data: dict) -> dict:
    """
    Validar integridad de datos cargados
    
    Args:
        data: Diccionario con DataFrames
        
    Returns:
        Diccionario con resultados de validación
    """
    results = {}
    
    # Validar IoT
    df_iot = data['iot']
    results['iot'] = {
        'registros': len(df_iot),
        'duplicados': df_iot.duplicated().sum(),
        'valores_nulos': df_iot.isnull().sum().to_dict(),
        'camiones_unicos': df_iot['id_camion'].nunique() if 'id_camion' in df_iot.columns else None
    }
    
    # Validar Materiales
    df_mat = data['materiales']
    results['materiales'] = {
        'registros': len(df_mat),
        'duplicados': df_mat.duplicated().sum(),
        'valores_nulos': df_mat.isnull().sum().to_dict()
    }
    
    # Validar Proveedores
    df_prov = data['proveedores']
    results['proveedores'] = {
        'registros': len(df_prov),
        'duplicados': df_prov.duplicated().sum(),
        'valores_nulos': df_prov.isnull().sum().to_dict()
    }
    
    return results


if __name__ == "__main__":
    # Ejemplo de uso
    loader = DataLoader(data_dir="../data")
    data = loader.load_all_data()
    
    print("\n" + "="*70)
    print("VALIDACIÓN DE INTEGRIDAD DE DATOS")
    print("="*70)
    
    validation_results = validate_data_integrity(data)
    
    for source, results in validation_results.items():
        print(f"\n{source.upper()}:")
        print(f"  - Registros: {results['registros']}")
        print(f"  - Duplicados: {results['duplicados']}")
        print(f"  - Valores nulos: {sum(results['valores_nulos'].values())}")
