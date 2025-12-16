"""
Pipeline Principal CRISP-DM
Ejecuta todas las fases del proyecto de principio a fin.

Autor: Grupo 4 - GE703 UNI
Proyecto: Predicción de Fallas Críticas - Shougang Hierro Perú

Uso:
    python main_pipeline.py
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

import pandas as pd
import numpy as np
from datetime import datetime
import logging

# Importar módulos propios
from data.load_data import DataLoader
from data.integrate_mdm import MDMIntegrator
from features.engineering import FeatureEngineer
from features.preprocessing import DataPreprocessor
from models.train import ModelTrainer

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('pipeline.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class CRISPDMPipeline:
    """
    Pipeline completo siguiendo metodología CRISP-DM
    
    Fases:
        1. Business Understanding (ya documentado en readme.md)
        2. Data Understanding & Loading
        3. Data Preparation
        4. Modeling
        5. Evaluation
        6. Deployment (exportación de modelo)
    """
    
    def __init__(self, data_dir: str = "data"):
        """
        Inicializar pipeline
        
        Args:
            data_dir: Directorio con archivos de datos
        """
        self.data_dir = data_dir
        self.data = None
        self.df_integrated = None
        self.df_features = None
        self.data_split = None
        self.trainer = None
        self.best_model = None
        
        logger.info("="*70)
        logger.info("PIPELINE CRISP-DM - PREDICCIÓN DE FALLAS CRÍTICAS")
        logger.info("Shougang Hierro Perú S.A.A.")
        logger.info("="*70 + "\n")
    
    def phase_1_business_understanding(self):
        """
        Fase 1: Comprensión del Negocio
        (Ya documentado en readme.md y notebooks/01_business_understanding.ipynb)
        """
        logger.info("\n" + "🎯 FASE 1: COMPRENSIÓN DEL NEGOCIO")
        logger.info("="*70)
        logger.info("✅ Problema definido: Predicción de fallas críticas en camiones")
        logger.info("✅ Objetivo: Recall ≥ 80%, F1-Score ≥ 80%, ROC-AUC ≥ 0.80")
        logger.info("✅ Impacto esperado: Reducir paradas no planificadas en 30%")
        logger.info("="*70)
    
    def phase_2_data_understanding(self):
        """
        Fase 2: Comprensión y Carga de Datos
        """
        logger.info("\n" + "📊 FASE 2: COMPRENSIÓN Y CARGA DE DATOS")
        logger.info("="*70)
        
        # Cargar datos
        loader = DataLoader(data_dir=self.data_dir)
        self.data = loader.load_all_data()
        
        # Estadísticas básicas
        logger.info("\n📈 ESTADÍSTICAS BÁSICAS:")
        logger.info(f"IoT: {len(self.data['iot'])} registros")
        logger.info(f"Materiales: {len(self.data['materiales'])} registros")
        logger.info(f"Proveedores: {len(self.data['proveedores'])} registros")
        logger.info("="*70)
        
        return self.data
    
    def phase_3_data_preparation(self):
        """
        Fase 3: Preparación de Datos
        """
        logger.info("\n" + "🔧 FASE 3: PREPARACIÓN DE DATOS")
        logger.info("="*70)
        
        # 3.1 Integración MDM
        logger.info("\n📦 3.1 Integración de Fuentes de Datos")
        integrator = MDMIntegrator(
            df_iot=self.data['iot'],
            df_materiales=self.data['materiales'],
            df_proveedores=self.data['proveedores']
        )
        self.df_integrated = integrator.integrate_datasets()
        
        # 3.1.5 Aumentar datos si son muy pocos
        logger.info("\n📊 3.1.5 Aumento de Datos (Data Augmentation)")
        if len(self.df_integrated) < 100:
            from src.data.augment_data import augment_integrated_data
            logger.info(f"⚠️ Solo {len(self.df_integrated)} registros. Aumentando dataset...")
            self.df_integrated = augment_integrated_data(
                self.df_integrated, 
                target_size=400,  # Reducido para evitar overfitting
                failure_rate=0.35  # 35% fallas, 65% normales (MÁS BALANCEADO)
            )
        else:
            logger.info(f"✅ Dataset tiene {len(self.df_integrated)} registros (suficiente)")
        
        # 3.2 Feature Engineering
        logger.info("\n⚙️ 3.2 Feature Engineering")
        engineer = FeatureEngineer(self.df_integrated)
        self.df_features = engineer.create_all_features()
        
        # 3.3 Preprocesamiento
        logger.info("\n🔨 3.3 Preprocesamiento")
        preprocessor = DataPreprocessor(self.df_features, target_col='falla_critica')
        preprocessor.handle_missing_values(strategy='median')
        preprocessor.encode_categorical_variables(method='label')
        preprocessor.scale_numeric_features(scaler_type='standard')
        
        # 3.4 Split de datos
        logger.info("\n✂️ 3.4 Split de Datos")
        self.data_split = preprocessor.split_data(test_size=0.2, val_size=0.15)
        
        # Guardar preprocessors
        preprocessor.save_preprocessors(output_dir='models')
        
        # Guardar datos procesados
        self._save_processed_data()
        
        logger.info("="*70)
        
        return self.df_features, self.data_split
    
    def phase_4_modeling(self, tune_hyperparams: bool = False):
        """
        Fase 4: Modelado
        
        Args:
            tune_hyperparams: Si True, realiza hyperparameter tuning (más lento)
        """
        logger.info("\n" + "🤖 FASE 4: MODELADO")
        logger.info("="*70)
        
        # Inicializar trainer
        self.trainer = ModelTrainer(
            X_train=self.data_split['X_train'],
            y_train=self.data_split['y_train'],
            X_val=self.data_split['X_val'],
            y_val=self.data_split['y_val']
        )
        
        # Entrenar todos los modelos
        results = self.trainer.train_all_models(tune=tune_hyperparams)
        
        logger.info("="*70)
        
        return results
    
    def phase_5_evaluation(self):
        """
        Fase 5: Evaluación
        """
        logger.info("\n" + "📈 FASE 5: EVALUACIÓN")
        logger.info("="*70)
        
        # Obtener resultados comparativos
        df_results = self.trainer.get_results_dataframe()
        
        logger.info("\n📊 COMPARACIÓN DE MODELOS:")
        print(df_results.to_string(index=False))
        
        # Seleccionar mejor modelo
        best_model_name, self.best_model, best_metrics = self.trainer.get_best_model(metric='recall')
        
        logger.info("\n🏆 MEJOR MODELO SELECCIONADO:")
        logger.info(f"Modelo: {best_model_name}")
        logger.info(f"Recall: {best_metrics['recall']:.4f} (Objetivo: ≥ 0.80)")
        logger.info(f"F1-Score: {best_metrics['f1_score']:.4f} (Objetivo: ≥ 0.80)")
        logger.info(f"ROC-AUC: {best_metrics['roc_auc']:.4f} (Objetivo: ≥ 0.80)")
        
        # Verificar cumplimiento de objetivos
        objectives_met = {
            'Recall ≥ 0.80': best_metrics['recall'] >= 0.80,
            'F1-Score ≥ 0.80': best_metrics['f1_score'] >= 0.80,
            'ROC-AUC ≥ 0.80': best_metrics['roc_auc'] >= 0.80 if best_metrics['roc_auc'] else False
        }
        
        logger.info("\n✅ CUMPLIMIENTO DE OBJETIVOS:")
        for objective, met in objectives_met.items():
            status = "✅" if met else "❌"
            logger.info(f"{status} {objective}")
        
        logger.info("="*70)
        
        # Guardar resultados
        df_results.to_csv('reports/model_comparison.csv', index=False)
        logger.info("📄 Resultados guardados en reports/model_comparison.csv")
        
        return df_results, best_metrics
    
    def phase_6_deployment(self):
        """
        Fase 6: Despliegue
        """
        logger.info("\n" + "🚀 FASE 6: DESPLIEGUE")
        logger.info("="*70)
        
        # Guardar mejor modelo
        self.trainer.save_best_model(output_path='models/best_model.pkl')
        
        # Crear informe de despliegue
        deployment_info = {
            'fecha_entrenamiento': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'modelo': self.trainer.get_best_model()[0],
            'registros_entrenamiento': len(self.data_split['X_train']),
            'features': list(self.data_split['X_train'].columns),
            'metricas': self.trainer.get_best_model()[2]
        }
        
        # Guardar info de despliegue
        import json
        with open('models/deployment_info.json', 'w') as f:
            # Convertir confusion_matrix a lista para JSON
            deployment_info['metricas']['confusion_matrix'] = deployment_info['metricas']['confusion_matrix'].tolist()
            json.dump(deployment_info, f, indent=2, default=str)
        
        logger.info("✅ Modelo listo para despliegue")
        logger.info("📄 Información guardada en models/deployment_info.json")
        logger.info("="*70)
        
        return deployment_info
    
    def _save_processed_data(self):
        """Guardar datos procesados"""
        os.makedirs('data/processed', exist_ok=True)
        
        # Guardar dataset integrado
        self.df_features.to_csv('data/processed/dataset_integrado.csv', index=False)
        logger.info("💾 Dataset integrado guardado: data/processed/dataset_integrado.csv")
        
        # Guardar splits
        self.data_split['X_train'].to_csv('data/processed/X_train.csv', index=False)
        self.data_split['X_test'].to_csv('data/processed/X_test.csv', index=False)
        self.data_split['y_train'].to_csv('data/processed/y_train.csv', index=False)
        self.data_split['y_test'].to_csv('data/processed/y_test.csv', index=False)
        logger.info("💾 Datasets de entrenamiento y prueba guardados")
    
    def run_full_pipeline(self, tune_hyperparams: bool = False):
        """
        Ejecutar pipeline completo
        
        Args:
            tune_hyperparams: Si True, realiza hyperparameter tuning
        """
        start_time = datetime.now()
        
        try:
            # Ejecutar todas las fases
            self.phase_1_business_understanding()
            self.phase_2_data_understanding()
            self.phase_3_data_preparation()
            self.phase_4_modeling(tune_hyperparams=tune_hyperparams)
            self.phase_5_evaluation()
            self.phase_6_deployment()
            
            # Resumen final
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            logger.info("\n" + "="*70)
            logger.info("✅ PIPELINE COMPLETADO EXITOSAMENTE")
            logger.info(f"⏱️ Tiempo total: {duration:.2f} segundos ({duration/60:.2f} minutos)")
            logger.info("="*70)
            
            logger.info("\n📂 ARCHIVOS GENERADOS:")
            logger.info("  - data/processed/dataset_integrado.csv")
            logger.info("  - models/best_model.pkl")
            logger.info("  - models/scalers.pkl")
            logger.info("  - models/encoders.pkl")
            logger.info("  - models/deployment_info.json")
            logger.info("  - reports/model_comparison.csv")
            logger.info("  - pipeline.log")
            
        except Exception as e:
            logger.error(f"\n❌ ERROR EN EL PIPELINE: {str(e)}", exc_info=True)
            raise


if __name__ == "__main__":
    # Ejecutar pipeline completo
    pipeline = CRISPDMPipeline(data_dir="data")
    
    # Opción 1: Ejecución rápida (sin tuning)
    pipeline.run_full_pipeline(tune_hyperparams=False)
    
    # Opción 2: Ejecución completa con tuning (más lento pero mejor resultado)
    # pipeline.run_full_pipeline(tune_hyperparams=True)
    
    print("\n✅ Pipeline finalizado. Revisa pipeline.log para detalles completos.")
