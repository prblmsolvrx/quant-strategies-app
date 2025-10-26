# Advanced Machine Learning Model Management System
# Production-ready ML model lifecycle management with versioning, monitoring, and A/B testing

import asyncio
import pickle
import json
import hashlib
import time
import logging
from typing import Dict, List, Optional, Any, Callable, Union, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
from pathlib import Path
import threading
import numpy as np
import pandas as pd
from collections import defaultdict, deque
import joblib
import mlflow
import mlflow.sklearn
import mlflow.pytorch
import mlflow.tensorflow
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import warnings
warnings.filterwarnings('ignore')

class ModelType(Enum):
    """Model type enumeration"""
    CLASSIFICATION = "classification"
    REGRESSION = "regression"
    TIME_SERIES = "time_series"
    REINFORCEMENT_LEARNING = "reinforcement_learning"
    DEEP_LEARNING = "deep_learning"
    ENSEMBLE = "ensemble"

class ModelStatus(Enum):
    """Model status enumeration"""
    TRAINING = "training"
    TRAINED = "trained"
    VALIDATING = "validating"
    VALIDATED = "validated"
    DEPLOYED = "deployed"
    RETIRED = "retired"
    FAILED = "failed"

class ModelFramework(Enum):
    """Model framework enumeration"""
    SKLEARN = "sklearn"
    PYTORCH = "pytorch"
    TENSORFLOW = "tensorflow"
    XGBOOST = "xgboost"
    LIGHTGBM = "lightgbm"
    CUSTOM = "custom"

@dataclass
class ModelMetadata:
    """Model metadata"""
    model_id: str
    name: str
    version: str
    model_type: ModelType
    framework: ModelFramework
    created_at: datetime
    updated_at: datetime
    status: ModelStatus
    description: str = ""
    tags: List[str] = field(default_factory=list)
    hyperparameters: Dict[str, Any] = field(default_factory=dict)
    training_data_hash: str = ""
    model_hash: str = ""
    file_size_bytes: int = 0
    dependencies: List[str] = field(default_factory=list)

@dataclass
class ModelPerformance:
    """Model performance metrics"""
    model_id: str
    metric_name: str
    metric_value: float
    metric_type: str  # 'accuracy', 'precision', 'recall', 'f1', 'auc', 'mse', 'mae', 'r2'
    dataset_split: str  # 'train', 'validation', 'test'
    timestamp: datetime
    additional_metrics: Dict[str, float] = field(default_factory=dict)

@dataclass
class ModelPrediction:
    """Model prediction record"""
    model_id: str
    input_data_hash: str
    prediction: Any
    confidence: float
    timestamp: datetime
    execution_time_ms: float
    input_features: Dict[str, Any] = field(default_factory=dict)

class ModelVersionManager:
    """Model version management system"""
    
    def __init__(self, model_store_path: str = "models"):
        self.model_store_path = Path(model_store_path)
        self.model_store_path.mkdir(exist_ok=True)
        
        self.logger = logging.getLogger("ModelVersionManager")
        self.models: Dict[str, Dict[str, ModelMetadata]] = defaultdict(dict)
        self.current_versions: Dict[str, str] = {}
        
        # Load existing models
        self._load_existing_models()
    
    def _load_existing_models(self):
        """Load existing models from storage"""
        try:
            metadata_file = self.model_store_path / "model_metadata.json"
            if metadata_file.exists():
                with open(metadata_file, 'r') as f:
                    data = json.load(f)
                
                for model_name, versions in data.items():
                    for version, metadata_dict in versions.items():
                        metadata = ModelMetadata(**metadata_dict)
                        self.models[model_name][version] = metadata
                        
                        # Set current version
                        if metadata.status == ModelStatus.DEPLOYED:
                            self.current_versions[model_name] = version
                
                self.logger.info(f"Loaded {len(self.models)} models with versions")
        except Exception as e:
            self.logger.error(f"Error loading existing models: {e}")
    
    def _save_metadata(self):
        """Save model metadata to storage"""
        try:
            metadata_file = self.model_store_path / "model_metadata.json"
            
            # Convert to serializable format
            data = {}
            for model_name, versions in self.models.items():
                data[model_name] = {}
                for version, metadata in versions.items():
                    data[model_name][version] = {
                        'model_id': metadata.model_id,
                        'name': metadata.name,
                        'version': metadata.version,
                        'model_type': metadata.model_type.value,
                        'framework': metadata.framework.value,
                        'created_at': metadata.created_at.isoformat(),
                        'updated_at': metadata.updated_at.isoformat(),
                        'status': metadata.status.value,
                        'description': metadata.description,
                        'tags': metadata.tags,
                        'hyperparameters': metadata.hyperparameters,
                        'training_data_hash': metadata.training_data_hash,
                        'model_hash': metadata.model_hash,
                        'file_size_bytes': metadata.file_size_bytes,
                        'dependencies': metadata.dependencies
                    }
            
            with open(metadata_file, 'w') as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            self.logger.error(f"Error saving model metadata: {e}")
    
    def register_model(self, model: Any, metadata: ModelMetadata, training_data: Optional[pd.DataFrame] = None) -> str:
        """Register a new model version"""
        try:
            # Generate model hash
            model_bytes = pickle.dumps(model)
            model_hash = hashlib.sha256(model_bytes).hexdigest()
            metadata.model_hash = model_hash
            metadata.file_size_bytes = len(model_bytes)
            
            # Generate training data hash if provided
            if training_data is not None:
                data_hash = hashlib.sha256(training_data.to_string().encode()).hexdigest()
                metadata.training_data_hash = data_hash
            
            # Save model to storage
            model_path = self.model_store_path / metadata.name / metadata.version
            model_path.mkdir(parents=True, exist_ok=True)
            
            model_file = model_path / "model.pkl"
            with open(model_file, 'wb') as f:
                pickle.dump(model, f)
            
            # Save metadata
            metadata_file = model_path / "metadata.json"
            with open(metadata_file, 'w') as f:
                json.dump({
                    'model_id': metadata.model_id,
                    'name': metadata.name,
                    'version': metadata.version,
                    'model_type': metadata.model_type.value,
                    'framework': metadata.framework.value,
                    'created_at': metadata.created_at.isoformat(),
                    'updated_at': metadata.updated_at.isoformat(),
                    'status': metadata.status.value,
                    'description': metadata.description,
                    'tags': metadata.tags,
                    'hyperparameters': metadata.hyperparameters,
                    'training_data_hash': metadata.training_data_hash,
                    'model_hash': metadata.model_hash,
                    'file_size_bytes': metadata.file_size_bytes,
                    'dependencies': metadata.dependencies
                }, f, indent=2)
            
            # Update in-memory storage
            self.models[metadata.name][metadata.version] = metadata
            
            # Save to persistent storage
            self._save_metadata()
            
            self.logger.info(f"Registered model {metadata.name} version {metadata.version}")
            return metadata.model_id
            
        except Exception as e:
            self.logger.error(f"Error registering model: {e}")
            raise
    
    def load_model(self, model_name: str, version: Optional[str] = None) -> Tuple[Any, ModelMetadata]:
        """Load model from storage"""
        try:
            if version is None:
                version = self.current_versions.get(model_name)
                if version is None:
                    raise ValueError(f"No current version for model {model_name}")
            
            if model_name not in self.models or version not in self.models[model_name]:
                raise ValueError(f"Model {model_name} version {version} not found")
            
            metadata = self.models[model_name][version]
            
            # Load model
            model_path = self.model_store_path / model_name / version / "model.pkl"
            with open(model_path, 'rb') as f:
                model = pickle.load(f)
            
            self.logger.info(f"Loaded model {model_name} version {version}")
            return model, metadata
            
        except Exception as e:
            self.logger.error(f"Error loading model: {e}")
            raise
    
    def deploy_model(self, model_name: str, version: str) -> bool:
        """Deploy model as current version"""
        try:
            if model_name not in self.models or version not in self.models[model_name]:
                raise ValueError(f"Model {model_name} version {version} not found")
            
            # Update status
            metadata = self.models[model_name][version]
            metadata.status = ModelStatus.DEPLOYED
            metadata.updated_at = datetime.now()
            
            # Set as current version
            self.current_versions[model_name] = version
            
            # Save changes
            self._save_metadata()
            
            self.logger.info(f"Deployed model {model_name} version {version}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error deploying model: {e}")
            return False
    
    def list_models(self) -> Dict[str, List[str]]:
        """List all models and their versions"""
        return {
            model_name: list(versions.keys())
            for model_name, versions in self.models.items()
        }
    
    def get_model_info(self, model_name: str, version: Optional[str] = None) -> ModelMetadata:
        """Get model information"""
        if version is None:
            version = self.current_versions.get(model_name)
            if version is None:
                raise ValueError(f"No current version for model {model_name}")
        
        if model_name not in self.models or version not in self.models[model_name]:
            raise ValueError(f"Model {model_name} version {version} not found")
        
        return self.models[model_name][version]

class ModelPerformanceMonitor:
    """Model performance monitoring system"""
    
    def __init__(self):
        self.logger = logging.getLogger("ModelPerformanceMonitor")
        self.performance_history: Dict[str, deque] = defaultdict(lambda: deque(maxlen=10000))
        self.predictions: Dict[str, deque] = defaultdict(lambda: deque(maxlen=10000))
        
        # Performance thresholds
        self.performance_thresholds = {
            'accuracy': {'warning': 0.8, 'critical': 0.7},
            'precision': {'warning': 0.8, 'critical': 0.7},
            'recall': {'warning': 0.8, 'critical': 0.7},
            'f1': {'warning': 0.8, 'critical': 0.7},
            'auc': {'warning': 0.8, 'critical': 0.7},
            'mse': {'warning': 0.1, 'critical': 0.2},
            'mae': {'warning': 0.1, 'critical': 0.2},
            'r2': {'warning': 0.7, 'critical': 0.5}
        }
    
    def record_performance(self, performance: ModelPerformance):
        """Record model performance"""
        self.performance_history[performance.model_id].append(performance)
        
        # Check performance thresholds
        self._check_performance_thresholds(performance)
    
    def record_prediction(self, prediction: ModelPrediction):
        """Record model prediction"""
        self.predictions[prediction.model_id].append(prediction)
    
    def _check_performance_thresholds(self, performance: ModelPerformance):
        """Check performance against thresholds"""
        if performance.metric_name in self.performance_thresholds:
            thresholds = self.performance_thresholds[performance.metric_name]
            
            if performance.metric_value < thresholds['critical']:
                self.logger.critical(
                    f"CRITICAL: Model {performance.model_id} {performance.metric_name} "
                    f"({performance.metric_value:.4f}) below critical threshold "
                    f"({thresholds['critical']:.4f})"
                )
            elif performance.metric_value < thresholds['warning']:
                self.logger.warning(
                    f"WARNING: Model {performance.model_id} {performance.metric_name} "
                    f"({performance.metric_value:.4f}) below warning threshold "
                    f"({thresholds['warning']:.4f})"
                )
    
    def get_performance_summary(self, model_id: str) -> Dict[str, Any]:
        """Get performance summary for a model"""
        if model_id not in self.performance_history:
            return {}
        
        performances = list(self.performance_history[model_id])
        predictions = list(self.predictions[model_id])
        
        # Calculate performance trends
        recent_performances = performances[-10:] if len(performances) >= 10 else performances
        
        performance_summary = {
            'total_evaluations': len(performances),
            'total_predictions': len(predictions),
            'recent_performance': {},
            'performance_trend': {},
            'prediction_stats': {}
        }
        
        # Recent performance metrics
        for perf in recent_performances:
            if perf.metric_name not in performance_summary['recent_performance']:
                performance_summary['recent_performance'][perf.metric_name] = []
            performance_summary['recent_performance'][perf.metric_name].append(perf.metric_value)
        
        # Calculate averages
        for metric_name, values in performance_summary['recent_performance'].items():
            performance_summary['recent_performance'][metric_name] = {
                'avg': np.mean(values),
                'min': np.min(values),
                'max': np.max(values),
                'std': np.std(values)
            }
        
        # Performance trend
        if len(performances) >= 2:
            for metric_name in set(p.metric_name for p in performances):
                metric_values = [p.metric_value for p in performances if p.metric_name == metric_name]
                if len(metric_values) >= 2:
                    trend = np.polyfit(range(len(metric_values)), metric_values, 1)[0]
                    performance_summary['performance_trend'][metric_name] = trend
        
        # Prediction statistics
        if predictions:
            execution_times = [p.execution_time_ms for p in predictions]
            confidences = [p.confidence for p in predictions]
            
            performance_summary['prediction_stats'] = {
                'avg_execution_time_ms': np.mean(execution_times),
                'avg_confidence': np.mean(confidences),
                'min_confidence': np.min(confidences),
                'max_confidence': np.max(confidences)
            }
        
        return performance_summary

class ModelABTester:
    """A/B testing system for models"""
    
    def __init__(self):
        self.logger = logging.getLogger("ModelABTester")
        self.active_tests: Dict[str, Dict] = {}
        self.test_results: Dict[str, List] = defaultdict(list)
    
    def create_ab_test(self, test_name: str, model_a_id: str, model_b_id: str, 
                      traffic_split: float = 0.5, duration_days: int = 7) -> str:
        """Create A/B test"""
        test_id = f"{test_name}_{datetime.now().timestamp()}"
        
        test_config = {
            'test_id': test_id,
            'test_name': test_name,
            'model_a_id': model_a_id,
            'model_b_id': model_b_id,
            'traffic_split': traffic_split,
            'duration_days': duration_days,
            'start_time': datetime.now(),
            'end_time': datetime.now() + timedelta(days=duration_days),
            'status': 'active',
            'results': {'model_a': [], 'model_b': []}
        }
        
        self.active_tests[test_id] = test_config
        self.logger.info(f"Created A/B test {test_name} with ID {test_id}")
        
        return test_id
    
    def route_prediction(self, test_id: str, input_data: Any) -> Tuple[str, str]:
        """Route prediction to appropriate model in A/B test"""
        if test_id not in self.active_tests:
            raise ValueError(f"A/B test {test_id} not found")
        
        test_config = self.active_tests[test_id]
        
        if datetime.now() > test_config['end_time']:
            test_config['status'] = 'completed'
            raise ValueError(f"A/B test {test_id} has ended")
        
        # Random routing based on traffic split
        import random
        if random.random() < test_config['traffic_split']:
            return test_config['model_a_id'], 'A'
        else:
            return test_config['model_b_id'], 'B'
    
    def record_test_result(self, test_id: str, variant: str, result: Dict[str, Any]):
        """Record A/B test result"""
        if test_id not in self.active_tests:
            raise ValueError(f"A/B test {test_id} not found")
        
        self.active_tests[test_id]['results'][f'model_{variant.lower()}'].append({
            'timestamp': datetime.now(),
            'result': result
        })
    
    def get_test_results(self, test_id: str) -> Dict[str, Any]:
        """Get A/B test results"""
        if test_id not in self.active_tests:
            raise ValueError(f"A/B test {test_id} not found")
        
        test_config = self.active_tests[test_id]
        results_a = test_config['results']['model_a']
        results_b = test_config['results']['model_b']
        
        # Calculate statistics
        stats_a = self._calculate_test_statistics(results_a)
        stats_b = self._calculate_test_statistics(results_b)
        
        # Statistical significance test
        significance = self._calculate_significance(results_a, results_b)
        
        return {
            'test_id': test_id,
            'test_name': test_config['test_name'],
            'status': test_config['status'],
            'model_a_stats': stats_a,
            'model_b_stats': stats_b,
            'significance': significance,
            'recommendation': self._get_recommendation(stats_a, stats_b, significance)
        }
    
    def _calculate_test_statistics(self, results: List[Dict]) -> Dict[str, Any]:
        """Calculate test statistics"""
        if not results:
            return {}
        
        # Extract metrics (assuming results contain 'accuracy', 'precision', etc.)
        metrics = {}
        for result in results:
            for metric_name, value in result['result'].items():
                if metric_name not in metrics:
                    metrics[metric_name] = []
                metrics[metric_name].append(value)
        
        # Calculate statistics for each metric
        stats = {}
        for metric_name, values in metrics.items():
            stats[metric_name] = {
                'count': len(values),
                'mean': np.mean(values),
                'std': np.std(values),
                'min': np.min(values),
                'max': np.max(values)
            }
        
        return stats
    
    def _calculate_significance(self, results_a: List[Dict], results_b: List[Dict]) -> Dict[str, Any]:
        """Calculate statistical significance"""
        if not results_a or not results_b:
            return {'significant': False, 'p_value': 1.0}
        
        # Extract common metrics
        common_metrics = set()
        for result in results_a + results_b:
            common_metrics.update(result['result'].keys())
        
        significance_results = {}
        
        for metric in common_metrics:
            values_a = [r['result'][metric] for r in results_a if metric in r['result']]
            values_b = [r['result'][metric] for r in results_b if metric in r['result']]
            
            if values_a and values_b:
                # Simple t-test (in practice, you'd use scipy.stats.ttest_ind)
                from scipy import stats
                try:
                    t_stat, p_value = stats.ttest_ind(values_a, values_b)
                    significance_results[metric] = {
                        'p_value': p_value,
                        'significant': p_value < 0.05,
                        't_statistic': t_stat
                    }
                except:
                    significance_results[metric] = {
                        'p_value': 1.0,
                        'significant': False,
                        't_statistic': 0
                    }
        
        return significance_results
    
    def _get_recommendation(self, stats_a: Dict, stats_b: Dict, significance: Dict) -> str:
        """Get recommendation based on test results"""
        # Simple recommendation logic
        if not stats_a or not stats_b:
            return "Insufficient data"
        
        # Compare primary metric (assuming 'accuracy' is primary)
        if 'accuracy' in stats_a and 'accuracy' in stats_b:
            if significance.get('accuracy', {}).get('significant', False):
                if stats_a['accuracy']['mean'] > stats_b['accuracy']['mean']:
                    return "Model A is significantly better"
                else:
                    return "Model B is significantly better"
            else:
                return "No significant difference detected"
        
        return "Unable to determine recommendation"

class ModelManager:
    """Main model management system"""
    
    def __init__(self, model_store_path: str = "models"):
        self.logger = logging.getLogger("ModelManager")
        
        # Initialize components
        self.version_manager = ModelVersionManager(model_store_path)
        self.performance_monitor = ModelPerformanceMonitor()
        self.ab_tester = ModelABTester()
        
        # Model registry
        self.model_registry: Dict[str, Any] = {}
        
        # Initialize MLflow
        try:
            mlflow.set_tracking_uri("file:./mlruns")
            self.mlflow_available = True
        except Exception as e:
            self.logger.warning(f"MLflow not available: {e}")
            self.mlflow_available = False
    
    def train_and_register_model(self, model: Any, model_name: str, version: str,
                                model_type: ModelType, framework: ModelFramework,
                                training_data: pd.DataFrame, test_data: pd.DataFrame,
                                hyperparameters: Dict[str, Any] = None,
                                description: str = "") -> str:
        """Train and register a model"""
        try:
            # Generate model ID
            model_id = f"{model_name}_{version}_{datetime.now().timestamp()}"
            
            # Create metadata
            metadata = ModelMetadata(
                model_id=model_id,
                name=model_name,
                version=version,
                model_type=model_type,
                framework=framework,
                created_at=datetime.now(),
                updated_at=datetime.now(),
                status=ModelStatus.TRAINED,
                description=description,
                hyperparameters=hyperparameters or {}
            )
            
            # Register model
            model_id = self.version_manager.register_model(
                model, metadata, training_data
            )
            
            # Evaluate model
            self._evaluate_model(model, test_data, model_id, model_type)
            
            # Log to MLflow if available
            if self.mlflow_available:
                self._log_to_mlflow(model, metadata, training_data, test_data)
            
            self.logger.info(f"Trained and registered model {model_name} version {version}")
            return model_id
            
        except Exception as e:
            self.logger.error(f"Error training and registering model: {e}")
            raise
    
    def _evaluate_model(self, model: Any, test_data: pd.DataFrame, model_id: str, model_type: ModelType):
        """Evaluate model performance"""
        try:
            # Separate features and target
            X_test = test_data.drop(columns=['target'], errors='ignore')
            y_test = test_data['target'] if 'target' in test_data.columns else None
            
            if y_test is None:
                self.logger.warning("No target column found for evaluation")
                return
            
            # Make predictions
            predictions = model.predict(X_test)
            
            # Calculate metrics based on model type
            if model_type == ModelType.CLASSIFICATION:
                metrics = {
                    'accuracy': accuracy_score(y_test, predictions),
                    'precision': precision_score(y_test, predictions, average='weighted'),
                    'recall': recall_score(y_test, predictions, average='weighted'),
                    'f1': f1_score(y_test, predictions, average='weighted')
                }
                
                # AUC if binary classification
                if len(np.unique(y_test)) == 2:
                    try:
                        probabilities = model.predict_proba(X_test)[:, 1]
                        metrics['auc'] = roc_auc_score(y_test, probabilities)
                    except:
                        pass
            
            elif model_type == ModelType.REGRESSION:
                metrics = {
                    'mse': mean_squared_error(y_test, predictions),
                    'mae': mean_absolute_error(y_test, predictions),
                    'r2': r2_score(y_test, predictions)
                }
            
            else:
                metrics = {'custom_metric': 0.0}  # Placeholder
            
            # Record performance
            for metric_name, metric_value in metrics.items():
                performance = ModelPerformance(
                    model_id=model_id,
                    metric_name=metric_name,
                    metric_value=metric_value,
                    metric_type=metric_name,
                    dataset_split='test',
                    timestamp=datetime.now()
                )
                self.performance_monitor.record_performance(performance)
            
            self.logger.info(f"Evaluated model {model_id}: {metrics}")
            
        except Exception as e:
            self.logger.error(f"Error evaluating model: {e}")
    
    def _log_to_mlflow(self, model: Any, metadata: ModelMetadata, 
                      training_data: pd.DataFrame, test_data: pd.DataFrame):
        """Log model to MLflow"""
        try:
            with mlflow.start_run(run_name=f"{metadata.name}_{metadata.version}"):
                # Log parameters
                mlflow.log_params(metadata.hyperparameters)
                
                # Log metrics
                performance_summary = self.performance_monitor.get_performance_summary(metadata.model_id)
                for metric_name, stats in performance_summary.get('recent_performance', {}).items():
                    mlflow.log_metric(metric_name, stats['avg'])
                
                # Log model
                if metadata.framework == ModelFramework.SKLEARN:
                    mlflow.sklearn.log_model(model, "model")
                elif metadata.framework == ModelFramework.PYTORCH:
                    mlflow.pytorch.log_model(model, "model")
                elif metadata.framework == ModelFramework.TENSORFLOW:
                    mlflow.tensorflow.log_model(model, "model")
                else:
                    mlflow.log_model(model, "model")
                
                # Log data
                mlflow.log_artifact(training_data.to_csv(), "data")
                
        except Exception as e:
            self.logger.error(f"Error logging to MLflow: {e}")
    
    def predict(self, model_name: str, input_data: Any, version: Optional[str] = None) -> Any:
        """Make prediction using model"""
        try:
            # Load model
            model, metadata = self.version_manager.load_model(model_name, version)
            
            # Record prediction
            start_time = time.time()
            prediction = model.predict(input_data)
            execution_time = (time.time() - start_time) * 1000
            
            # Calculate confidence (simplified)
            confidence = 0.8  # In practice, you'd calculate this based on model type
            
            # Record prediction
            pred_record = ModelPrediction(
                model_id=metadata.model_id,
                input_data_hash=hashlib.sha256(str(input_data).encode()).hexdigest(),
                prediction=prediction,
                confidence=confidence,
                timestamp=datetime.now(),
                execution_time_ms=execution_time
            )
            self.performance_monitor.record_prediction(pred_record)
            
            return prediction
            
        except Exception as e:
            self.logger.error(f"Error making prediction: {e}")
            raise
    
    def get_model_summary(self) -> Dict[str, Any]:
        """Get comprehensive model summary"""
        return {
            'total_models': len(self.version_manager.models),
            'deployed_models': len(self.version_manager.current_versions),
            'model_list': self.version_manager.list_models(),
            'performance_summary': {
                model_id: self.performance_monitor.get_performance_summary(model_id)
                for model_id in self.performance_monitor.performance_history.keys()
            },
            'active_ab_tests': len(self.ab_tester.active_tests)
        }

# Global model manager
model_manager = ModelManager()

def get_model_manager() -> ModelManager:
    """Get global model manager"""
    return model_manager

def train_model(model: Any, model_name: str, version: str, model_type: ModelType,
               framework: ModelFramework, training_data: pd.DataFrame,
               test_data: pd.DataFrame, **kwargs) -> str:
    """Convenience function to train and register a model"""
    return model_manager.train_and_register_model(
        model, model_name, version, model_type, framework,
        training_data, test_data, **kwargs
    )

def predict_with_model(model_name: str, input_data: Any, version: Optional[str] = None) -> Any:
    """Convenience function to make predictions"""
    return model_manager.predict(model_name, input_data, version)
