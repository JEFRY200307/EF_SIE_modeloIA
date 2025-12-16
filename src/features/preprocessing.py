"""
Módulo para preprocesamiento de datos.
Incluye escalado, encoding, imputación y split de datos.

Autor: Grupo 4 - GE703 UNI
Proyecto: Predicción de Fallas Críticas - Shougang Hierro Perú
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler, LabelEncoder, OneHotEncoder
from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
import joblib
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataPreprocessor:
    """Clase para preprocesar datos antes del entrenamiento"""
    
    def __init__(self, df: pd.DataFrame, target_col: str = 'falla_critica'):
        """
        Inicializar DataPreprocessor
        
        Args:
            df: DataFrame con features
            target_col: Nombre de la columna objetivo
        """
        self.df = df.copy()
        self.target_col = target_col
        self.scalers = {}
        self.encoders = {}
        
    def handle_missing_values(self, strategy: str = 'median') -> pd.DataFrame:
        """
        Imputar valores faltantes
        
        Args:
            strategy: Estrategia de imputación ('mean', 'median', 'most_frequent')
            
        Returns:
            DataFrame sin valores faltantes
        """
        logger.info(f"Imputando valores faltantes con estrategia: {strategy}...")
        
        df = self.df.copy()
        
        # Identificar columnas numéricas y categóricas
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        
        # Eliminar columnas que están completamente vacías
        empty_cols = df.columns[df.isna().all()].tolist()
        if empty_cols:
            logger.warning(f"⚠️ Eliminando {len(empty_cols)} columnas completamente vacías: {empty_cols}")
            df = df.drop(columns=empty_cols)
            # Actualizar listas de columnas
            numeric_cols = [col for col in numeric_cols if col not in empty_cols]
            categorical_cols = [col for col in categorical_cols if col not in empty_cols]
        
        # Imputar numéricos (solo columnas con al menos un valor no nulo)
        if numeric_cols:
            # Filtrar columnas numéricas que tienen al menos un valor
            valid_numeric_cols = [col for col in numeric_cols if df[col].notna().any()]
            if valid_numeric_cols:
                imputer_num = SimpleImputer(strategy=strategy)
                df[valid_numeric_cols] = imputer_num.fit_transform(df[valid_numeric_cols])
                logger.info(f"✅ Imputados {len(valid_numeric_cols)} columnas numéricas")
        
        # Imputar categóricos (solo columnas con al menos un valor)
        if categorical_cols:
            valid_categorical_cols = [col for col in categorical_cols if df[col].notna().any()]
            if valid_categorical_cols:
                imputer_cat = SimpleImputer(strategy='most_frequent')
                df[valid_categorical_cols] = imputer_cat.fit_transform(df[valid_categorical_cols])
                logger.info(f"✅ Imputados {len(valid_categorical_cols)} columnas categóricas")
        
        self.df = df
        return df
    
    def encode_categorical_variables(self, method: str = 'label') -> pd.DataFrame:
        """
        Codificar variables categóricas
        
        Args:
            method: Método de encoding ('label' o 'onehot')
            
        Returns:
            DataFrame con variables codificadas
        """
        logger.info(f"Codificando variables categóricas con método: {method}...")
        
        df = self.df.copy()
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        
        # Excluir columnas de fecha y target si existen
        exclude_cols = [self.target_col, 'timestamp', 'fecha', 'ultima_lectura']
        categorical_cols = [col for col in categorical_cols if col not in exclude_cols]
        
        if method == 'label':
            for col in categorical_cols:
                le = LabelEncoder()
                df[col] = le.fit_transform(df[col].astype(str))
                self.encoders[col] = le
                logger.info(f"  ✅ {col}: {len(le.classes_)} categorías")
        
        elif method == 'onehot':
            # One-Hot Encoding solo para columnas con pocas categorías
            for col in categorical_cols:
                n_unique = df[col].nunique()
                if n_unique <= 10:  # Límite de 10 categorías
                    dummies = pd.get_dummies(df[col], prefix=col, drop_first=True)
                    df = pd.concat([df, dummies], axis=1)
                    df.drop(col, axis=1, inplace=True)
                    logger.info(f"  ✅ {col}: {n_unique} categorías (OneHot)")
                else:
                    le = LabelEncoder()
                    df[col] = le.fit_transform(df[col].astype(str))
                    logger.info(f"  ⚠️ {col}: {n_unique} categorías (Label - demasiadas para OneHot)")
        
        self.df = df
        return df
    
    def scale_numeric_features(self, scaler_type: str = 'standard') -> pd.DataFrame:
        """
        Escalar variables numéricas
        
        Args:
            scaler_type: Tipo de escalador ('standard' o 'minmax')
            
        Returns:
            DataFrame con variables escaladas
        """
        logger.info(f"Escalando variables numéricas con: {scaler_type}...")
        
        df = self.df.copy()
        
        # Seleccionar columnas numéricas (excluir target)
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if self.target_col in numeric_cols:
            numeric_cols.remove(self.target_col)
        
        # Aplicar escalado
        if scaler_type == 'standard':
            scaler = StandardScaler()
        elif scaler_type == 'minmax':
            scaler = MinMaxScaler()
        else:
            raise ValueError(f"Scaler no soportado: {scaler_type}")
        
        if numeric_cols:
            df[numeric_cols] = scaler.fit_transform(df[numeric_cols])
            self.scalers['numeric'] = scaler
            logger.info(f"✅ Escaladas {len(numeric_cols)} columnas numéricas")
        
        self.df = df
        return df
    
    def split_data(self, test_size: float = 0.2, val_size: float = 0.15, random_state: int = 42) -> dict:
        """
        Dividir datos en entrenamiento, validación y prueba
        
        Args:
            test_size: Proporción para test set
            val_size: Proporción para validation set (del train set)
            random_state: Semilla aleatoria
            
        Returns:
            Diccionario con datasets split
        """
        logger.info("="*70)
        logger.info("DIVIDIENDO DATOS EN TRAIN/VALIDATION/TEST")
        logger.info("="*70)
        
        df = self.df.copy()
        
        # Verificar que existe el target
        if self.target_col not in df.columns:
            raise ValueError(f"Columna objetivo '{self.target_col}' no encontrada")
        
        # Separar features y target
        X = df.drop(columns=[self.target_col])
        y = df[self.target_col]
        
        # Eliminar columnas no numéricas residuales
        X_numeric = X.select_dtypes(include=[np.number])
        
        logger.info(f"Features: {X_numeric.shape[1]} columnas")
        logger.info(f"Target: {self.target_col}")
        logger.info(f"  - Clase 0: {(y == 0).sum()} ({(y == 0).mean()*100:.2f}%)")
        logger.info(f"  - Clase 1: {(y == 1).sum()} ({(y == 1).mean()*100:.2f}%)")
        
        # Split train/test (estratificado)
        X_train_val, X_test, y_train_val, y_test = train_test_split(
            X_numeric, y,
            test_size=test_size,
            random_state=random_state,
            stratify=y
        )
        
        # Split train/validation
        X_train, X_val, y_train, y_val = train_test_split(
            X_train_val, y_train_val,
            test_size=val_size / (1 - test_size),
            random_state=random_state,
            stratify=y_train_val
        )
        
        logger.info(f"\n✅ Split completado:")
        logger.info(f"  - Train: {X_train.shape[0]} registros ({X_train.shape[0]/len(df)*100:.1f}%)")
        logger.info(f"  - Validation: {X_val.shape[0]} registros ({X_val.shape[0]/len(df)*100:.1f}%)")
        logger.info(f"  - Test: {X_test.shape[0]} registros ({X_test.shape[0]/len(df)*100:.1f}%)")
        logger.info("="*70)
        
        return {
            'X_train': X_train,
            'X_val': X_val,
            'X_test': X_test,
            'y_train': y_train,
            'y_val': y_val,
            'y_test': y_test
        }
    
    def save_preprocessors(self, output_dir: str = '../../models'):
        """
        Guardar scalers y encoders
        
        Args:
            output_dir: Directorio de salida
        """
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        if self.scalers:
            joblib.dump(self.scalers, f"{output_dir}/scalers.pkl")
            logger.info(f"✅ Scalers guardados en {output_dir}/scalers.pkl")
        
        if self.encoders:
            joblib.dump(self.encoders, f"{output_dir}/encoders.pkl")
            logger.info(f"✅ Encoders guardados en {output_dir}/encoders.pkl")


if __name__ == "__main__":
    # Ejemplo de uso
    from load_data import DataLoader
    from integrate_mdm import MDMIntegrator
    from engineering import FeatureEngineer
    
    # Pipeline completo
    loader = DataLoader(data_dir="../../data")
    data = loader.load_all_data()
    
    integrator = MDMIntegrator(
        df_iot=data['iot'],
        df_materiales=data['materiales'],
        df_proveedores=data['proveedores']
    )
    df_integrated = integrator.integrate_datasets()
    
    engineer = FeatureEngineer(df_integrated)
    df_features = engineer.create_all_features()
    
    # Preprocesamiento
    preprocessor = DataPreprocessor(df_features, target_col='falla_critica')
    preprocessor.handle_missing_values(strategy='median')
    preprocessor.encode_categorical_variables(method='label')
    preprocessor.scale_numeric_features(scaler_type='standard')
    
    # Split
    data_split = preprocessor.split_data(test_size=0.2, val_size=0.15)
    
    print(f"\nX_train shape: {data_split['X_train'].shape}")
    print(f"X_val shape: {data_split['X_val'].shape}")
    print(f"X_test shape: {data_split['X_test'].shape}")
