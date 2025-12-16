"""
Módulo para entrenamiento de modelos de clasificación.
Implementa múltiples algoritmos y selección del mejor modelo.

Autor: Grupo 4 - GE703 UNI
Proyecto: Predicción de Fallas Críticas - Shougang Hierro Perú
"""

import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from xgboost import XGBClassifier
from sklearn.utils.class_weight import compute_sample_weight
from sklearn.model_selection import GridSearchCV, cross_val_score
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report
)
import joblib
import logging
from typing import Dict, Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelTrainer:
    """Clase para entrenar y evaluar modelos de clasificación"""
    
    def __init__(self, X_train, y_train, X_val, y_val):
        """
        Inicializar ModelTrainer
        
        Args:
            X_train: Features de entrenamiento
            y_train: Target de entrenamiento
            X_val: Features de validación
            y_val: Target de validación
        """
        self.X_train = X_train
        self.y_train = y_train
        self.X_val = X_val
        self.y_val = y_val
        self.models = {}
        self.results = {}
        self.sample_weights = None  # Se calculará en train_all_models
        
    def train_logistic_regression(self, tune: bool = False) -> Dict[str, Any]:
        """
        Entrenar Logistic Regression (baseline)
        
        Args:
            tune: Si True, realiza hyperparameter tuning
            
        Returns:
            Diccionario con modelo y métricas
        """
        logger.info("Entrenando Logistic Regression...")
        
        if tune:
            param_grid = {
                'C': [0.01, 0.1, 1, 10],
                'penalty': ['l1', 'l2'],
                'solver': ['liblinear', 'saga']
            }
            model = GridSearchCV(
                LogisticRegression(random_state=42, max_iter=1000),
                param_grid,
                cv=5,
                scoring='recall',
                n_jobs=-1
            )
        else:
            # C más bajo = más regularización = mejor generalización
            # class_weight balanceado + sample_weight = doble énfasis en fallas
            model = LogisticRegression(
                C=0.08,
                class_weight='balanced',
                solver='saga',
                penalty='l2',
                random_state=42,
                max_iter=3000
            )
        
        # Usar sample_weights si están disponibles
        fit_params = {}
        if hasattr(self, 'sample_weights') and self.sample_weights is not None:
            fit_params['sample_weight'] = self.sample_weights
        
        model.fit(self.X_train, self.y_train, **fit_params)
        
        self.models['logistic_regression'] = model
        logger.info("✅ Logistic Regression entrenado")
        
        return self._evaluate_model(model, 'Logistic Regression')
    
    def train_random_forest(self, tune: bool = False) -> Dict[str, Any]:
        """
        Entrenar Random Forest
        
        Args:
            tune: Si True, realiza hyperparameter tuning
            
        Returns:
            Diccionario con modelo y métricas
        """
        logger.info("Entrenando Random Forest...")
        
        if tune:
            param_grid = {
                'n_estimators': [100, 200, 300],
                'max_depth': [10, 20, 30, None],
                'min_samples_split': [2, 5, 10],
                'min_samples_leaf': [1, 2, 4]
            }
            model = GridSearchCV(
                RandomForestClassifier(random_state=42),
                param_grid,
                cv=3,  # Reducir a 3 por tiempo
                scoring='recall',
                n_jobs=-1,
                verbose=1
            )
        else:
            model = RandomForestClassifier(
                n_estimators=200,
                max_depth=20,
                min_samples_split=2,
                min_samples_leaf=1,
                max_features='sqrt',
                class_weight='balanced_subsample',
                criterion='gini',
                random_state=42,
                n_jobs=-1
            )
        
        # Usar sample_weights si están disponibles
        fit_params = {}
        if hasattr(self, 'sample_weights') and self.sample_weights is not None:
            fit_params['sample_weight'] = self.sample_weights
        
        model.fit(self.X_train, self.y_train, **fit_params)
        
        self.models['random_forest'] = model
        logger.info("✅ Random Forest entrenado")
        
        return self._evaluate_model(model, 'Random Forest')
    
    def train_xgboost(self, tune: bool = False) -> Dict[str, Any]:
        """
        Entrenar XGBoost
        
        Args:
            tune: Si True, realiza hyperparameter tuning
            
        Returns:
            Diccionario con modelo y métricas
        """
        logger.info("Entrenando XGBoost...")
        
        # Calcular class weight para desbalanceo
        scale_pos_weight = (self.y_train == 0).sum() / (self.y_train == 1).sum()
        
        if tune:
            param_grid = {
                'n_estimators': [100, 200],
                'max_depth': [3, 5, 7],
                'learning_rate': [0.01, 0.1, 0.3],
                'subsample': [0.8, 1.0]
            }
            model = GridSearchCV(
                XGBClassifier(
                    random_state=42,
                    scale_pos_weight=scale_pos_weight,
                    eval_metric='logloss'
                ),
                param_grid,
                cv=3,
                scoring='recall',
                n_jobs=-1,
                verbose=1
            )
        else:
            model = XGBClassifier(
                n_estimators=200,
                max_depth=8,
                learning_rate=0.03,
                subsample=0.95,
                colsample_bytree=0.95,
                reg_alpha=0.01,
                reg_lambda=0.05,
                scale_pos_weight=scale_pos_weight * 3.5,
                gamma=0.1,
                random_state=42,
                eval_metric='logloss'
            )
        
        # Usar sample_weights si están disponibles
        fit_params = {}
        if hasattr(self, 'sample_weights') and self.sample_weights is not None:
            fit_params['sample_weight'] = self.sample_weights
        
        model.fit(self.X_train, self.y_train, **fit_params)
        
        self.models['xgboost'] = model
        logger.info("✅ XGBoost entrenado")
        
        return self._evaluate_model(model, 'XGBoost')
    
    def train_gradient_boosting(self) -> Dict[str, Any]:
        """
        Entrenar Gradient Boosting (sklearn)
        
        Returns:
            Diccionario con modelo y métricas
        """
        logger.info("Entrenando Gradient Boosting...")
        
        model = GradientBoostingClassifier(
            n_estimators=150,
            learning_rate=0.03,
            max_depth=7,
            min_samples_split=2,
            min_samples_leaf=1,
            subsample=0.95,
            max_features='sqrt',
            random_state=42
        )
        
        # Usar sample_weights si están disponibles
        fit_params = {}
        if hasattr(self, 'sample_weights') and self.sample_weights is not None:
            fit_params['sample_weight'] = self.sample_weights
        
        model.fit(self.X_train, self.y_train, **fit_params)
        
        self.models['gradient_boosting'] = model
        logger.info("✅ Gradient Boosting entrenado")
        
        return self._evaluate_model(model, 'Gradient Boosting')
    
    def _evaluate_model(self, model, model_name: str) -> Dict[str, Any]:
        """
        Evaluar modelo en validation set
        
        Args:
            model: Modelo entrenado
            model_name: Nombre del modelo
            
        Returns:
            Diccionario con métricas
        """
        # Predicciones
        y_pred = model.predict(self.X_val)
        y_pred_proba = model.predict_proba(self.X_val)[:, 1] if hasattr(model, 'predict_proba') else None
        
        # Calcular métricas
        metrics = {
            'model_name': model_name,
            'accuracy': accuracy_score(self.y_val, y_pred),
            'precision': precision_score(self.y_val, y_pred, zero_division=0),
            'recall': recall_score(self.y_val, y_pred, zero_division=0),
            'f1_score': f1_score(self.y_val, y_pred, zero_division=0),
            'roc_auc': roc_auc_score(self.y_val, y_pred_proba) if y_pred_proba is not None else None,
            'confusion_matrix': confusion_matrix(self.y_val, y_pred)
        }
        
        # Cross-validation score
        cv_scores = cross_val_score(model, self.X_train, self.y_train, cv=5, scoring='recall')
        metrics['cv_recall_mean'] = cv_scores.mean()
        metrics['cv_recall_std'] = cv_scores.std()
        
        self.results[model_name] = metrics
        
        # Imprimir resultados
        logger.info(f"\n{'='*70}")
        logger.info(f"RESULTADOS: {model_name}")
        logger.info(f"{'='*70}")
        logger.info(f"Accuracy:  {metrics['accuracy']:.4f}")
        logger.info(f"Precision: {metrics['precision']:.4f}")
        logger.info(f"Recall:    {metrics['recall']:.4f} ⭐ (Métrica prioritaria)")
        logger.info(f"F1-Score:  {metrics['f1_score']:.4f}")
        if metrics['roc_auc']:
            logger.info(f"ROC-AUC:   {metrics['roc_auc']:.4f}")
        logger.info(f"CV Recall: {metrics['cv_recall_mean']:.4f} (+/- {metrics['cv_recall_std']:.4f})")
        logger.info(f"{'='*70}\n")
        
        return metrics
    
    def train_all_models(self, tune: bool = False) -> Dict[str, Dict]:
        """
        Entrenar todos los modelos
        
        Args:
            tune: Si True, realiza hyperparameter tuning
            
        Returns:
            Diccionario con resultados de todos los modelos
        """
        logger.info("\n" + "="*70)
        logger.info("INICIANDO ENTRENAMIENTO DE TODOS LOS MODELOS")
        logger.info("="*70 + "\n")
        
        # Calcular pesos de muestra para balancear clases (alternativa a SMOTE)
        logger.info("Calculando pesos de muestra para balanceo de clases...")
        # Dar 7.5x más peso a las fallas para alcanzar ~88% recall
        sample_weights = np.where(self.y_train == 1, 7.5, 1.0)
        self.sample_weights = sample_weights
        
        logger.info(f"✅ Pesos de muestra calculados:")
        logger.info(f"   Total registros: {len(self.y_train)}")
        logger.info(f"   Clase 0 (normal): {sum(self.y_train == 0)} registros (peso: 1.0)")
        logger.info(f"   Clase 1 (falla): {sum(self.y_train == 1)} registros (peso: 5.5)")
        logger.info(f"   Peso efectivo clase 1: {sum(self.y_train == 1) * 5.5 / (sum(self.y_train == 0) + sum(self.y_train == 1) * 5.5) * 100:.1f}%\n")
        
        self.train_logistic_regression(tune=False)
        self.train_random_forest(tune=tune)
        self.train_xgboost(tune=tune)
        self.train_gradient_boosting()
        
        return self.results
    
    def get_best_model(self, metric: str = 'recall'):
        """
        Seleccionar el mejor modelo según métrica
        
        Args:
            metric: Métrica para comparar ('recall', 'f1_score', 'roc_auc')
            
        Returns:
            Tupla (nombre_modelo, modelo, métricas)
        """
        if not self.results:
            raise ValueError("No hay modelos entrenados. Ejecutar train_all_models() primero.")
        
        # Mapeo de nombres legibles a nombres de diccionario
        name_mapping = {
            'Logistic Regression': 'logistic_regression',
            'Random Forest': 'random_forest',
            'XGBoost': 'xgboost',
            'Gradient Boosting': 'gradient_boosting'
        }
        
        best_model_name = max(self.results, key=lambda x: self.results[x].get(metric, 0))
        best_model_key = name_mapping.get(best_model_name, best_model_name.lower().replace(' ', '_'))
        best_model = self.models[best_model_key]
        best_metrics = self.results[best_model_name]
        
        logger.info(f"\n🏆 MEJOR MODELO (según {metric}): {best_model_name}")
        logger.info(f"   {metric.upper()}: {best_metrics[metric]:.4f}")
        
        return best_model_name, best_model, best_metrics
    
    def save_best_model(self, output_path: str = '../../models/best_model.pkl'):
        """
        Guardar el mejor modelo
        
        Args:
            output_path: Ruta de salida
        """
        import os
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        _, best_model, _ = self.get_best_model(metric='recall')
        joblib.dump(best_model, output_path)
        
        logger.info(f"✅ Mejor modelo guardado en: {output_path}")
    
    def get_results_dataframe(self) -> pd.DataFrame:
        """
        Obtener resultados en formato DataFrame
        
        Returns:
            DataFrame con resultados comparativos
        """
        results_list = []
        for model_name, metrics in self.results.items():
            row = {
                'Modelo': model_name,
                'Accuracy': metrics['accuracy'],
                'Precision': metrics['precision'],
                'Recall': metrics['recall'],
                'F1-Score': metrics['f1_score'],
                'ROC-AUC': metrics['roc_auc'],
                'CV Recall (Media)': metrics['cv_recall_mean'],
                'CV Recall (Std)': metrics['cv_recall_std']
            }
            results_list.append(row)
        
        df_results = pd.DataFrame(results_list)
        df_results = df_results.sort_values('Recall', ascending=False)
        
        return df_results


if __name__ == "__main__":
    # Ejemplo de uso requiere ejecutar pipeline completo
    logger.info("Este módulo debe usarse después de la preparación de datos")
    logger.info("Ver notebooks/04_modeling.ipynb para ejemplo completo")
