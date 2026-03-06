# MindOT State

## Overview
MindOT (Mind of Theseus) is a decision engine framework for structured reasoning about complex trade-offs.

## Branch Status
- **gamma**: f2a2e0e
- **morg-ws**: f2a2e0e + local commits (diverged)
  - Local commits add Owl/Metrologic/Advanced integrations

## Recent Updates (morg-ws)
- Added standalone Owl integration module (`mindot/owl.py`) - uses sklearn directly
- Added standalone Metrologic integration module (`mindot/metrologic.py`) - uses pandas_ta directly
- Added Advanced decision methods (`mindot/advanced.py`)
- Updated exports in `mindot/__init__.py`
- **Key change**: No external owl/metrologic package dependencies - standalone implementations

## Architecture

### Core Components
| Component | Description |
|-----------|-------------|
| `Engine` | Main decision engine that coordinates methods and models |
| `Decision` | Represents a decision result with outcome, confidence, explanation |
| `Method` | Abstract base class for decision-making methods |
| `Model` | Abstract base class for data/prediction models |

### Integration Modules

#### Owl Integration (`mindot/owl.py`)
- **OwlModel**: ML evaluation capabilities - AUC, LogLoss, accuracy, precision, recall, F1
- **OwlMethod**: Data-driven option weighting based on performance metrics
- **OwlFeatureAnalysis**: PCA and t-SNE for dimensionality reduction
- **Standalone**: Uses sklearn directly - no external owl package required

#### Metrologic Integration (`mindot/metrologic.py`)
- **MetrologicModel**: Technical analysis - SMA, EMA, RSI, MACD, Bollinger Bands
- **MetrologicMethod**: Trend-aware decision making with trading signals
- **StatisticalAnalyzer**: Statistical computations (mean, std, percentiles, CV, skewness, kurtosis)
- **Standalone**: Uses pandas_ta and sklearn directly - no external metrologic package required

#### Advanced Methods (`mindot/advanced.py`)
- **AdvancedDecisionModel**: Combined Owl + Metrologic capabilities
- **AdvancedDecisionMethod**: Unified analysis using statistical + technical methods
- **EnsembleDecisionMethod**: Weighted voting across multiple methods (weighted, unanimous, majority)

### Key Capabilities

1. **Option Evaluation**: Rank and weight options using multiple strategies
2. **Performance Metrics**: Calculate AUC, LogLoss, accuracy, precision, recall, F1
3. **Technical Analysis**: SMA, EMA, RSI, MACD, Bollinger Bands for time-series
4. **Trend Detection**: Identify bullish/bearish trends with R-squared strength
5. **Signal Generation**: Generate BUY/SELL signals from indicators
6. **Feature Analysis**: PCA and t-SNE for dimensionality reduction
7. **Statistical Analysis**: Mean, median, std, percentiles, CV, skewness, kurtosis
8. **Ensemble Methods**: Combine multiple methods with weighted voting

## Dependencies
- numpy (for calculations)
- sklearn (for metrics, PCA, t-SNE, clustering, regression)
- pandas (for data manipulation in technical analysis)
- pandas_ta (for technical indicators)

## Usage Examples

### Owl Evaluation
```python
from mindot import OwlModel, OwlMethod

# Create model with evaluation data
model = OwlModel('evaluator')
model.set_evaluation_data({
    'actual': [0, 1, 0, 1],
    'predicted': [0, 1, 0, 0],
    'probabilities': [0.2, 0.8, 0.3, 0.6]
})

# Get metrics
metrics = model._get_all_metrics()
# {'auc': 1.0, 'logloss': 0.32, 'accuracy': 0.75, 'precision': 0.75, 'recall': 0.75, 'f1': 0.75}

# Use with method for option weighting
method = OwlMethod('weighted_decision')
decision = method.evaluate({
    'options': [{'id': 'opt1', 'score': 0.8}, {'id': 'opt2', 'score': 0.6}],
    'evaluation_data': {'actual': [0, 1], 'predicted': [0, 1]}
})
```

### Owl Feature Analysis
```python
from mindot import OwlFeatureAnalysis

ofa = OwlFeatureAnalysis()
options = [
    {'id': 'opt1', 'features': {'speed': 0.8, 'accuracy': 0.9}},
    {'id': 'opt2', 'features': {'speed': 0.5, 'accuracy': 0.7}},
]
result = ofa.analyze_features(options, ['speed', 'accuracy'])
# result['pca'] contains principal components
# result['tsne'] contains t-SNE embeddings
```

### Metrologic Technical Analysis
```python
from mindot import MetrologicModel

model = MetrologicModel('analyzer')
model.set_data({
    'prices': {
        'close': [100, 102, 101, 103, 105, 107, 110, 108, 112, 115]
    }
})

# Get technical indicators
indicators = model.predict({'query': 'technical_indicators'})
# {'sma': {...}, 'rsi': {...}, 'macd': {...}, 'bollinger_bands': {...}}

# Get trend analysis
trend = model.predict({'query': 'trend_analysis'})
# {'direction': 'uptrend', 'strength': 'strong', 'r_squared': 0.85}
```

### Statistical Analysis
```python
from mindot import StatisticalAnalyzer

stat = StatisticalAnalyzer()
results = stat.analyze([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
# results['descriptive']: mean, median, std, etc.
# results['percentiles']: q1, q2, q3, iqr
# results['distribution']: skewness, kurtosis
```

### Advanced Combined Decision
```python
from mindot import AdvancedDecisionMethod, EnsembleDecisionMethod

# Combined Owl + Metrologic
method = AdvancedDecisionMethod('advanced')
decision = method.evaluate({
    'options': options,
    'evaluation_data': eval_data,
    'price_data': price_data
})

# Ensemble voting
ensemble = EnsembleDecisionMethod('ensemble', methods=[method1, method2, method3])
decision = ensemble.evaluate({
    'options': options,
    'voting_strategy': 'weighted'
})
```

## Integration Status

| Component | Status | Notes |
|-----------|--------|-------|
| Core (Engine, Decision, Method, Model) | ✅ Stable | Base framework |
| Glain Integration | ✅ Implemented | Query-based context |
| Senbot Tool | ✅ Implemented | Agent integration |
| Owl Integration | ✅ New | Standalone sklearn implementation |
| Metrologic Integration | ✅ New | Standalone pandas_ta implementation |
| Advanced Methods | ✅ New | Combined capabilities |
| Ensemble Methods | ✅ New | Multi-method voting |

## Testing
All new integrations tested and working:
- ✅ Owl metrics calculation (AUC, LogLoss, accuracy, precision, recall, F1)
- ✅ Option ranking with features
- ✅ PCA and t-SNE analysis
- ✅ Metrologic technical indicators (RSI, MACD, Bollinger, SMA, EMA)
- ✅ Trend detection with R-squared
- ✅ Statistical analysis (mean, std, percentiles, CV, skewness, kurtosis)
- ✅ Advanced combined decisions
- ✅ Ensemble voting (weighted, unanimous, majority)

## Comparison: Standalone vs External Packages

| Feature | Standalone (morg-ws) | External owl/metrologic |
|---------|---------------------|------------------------|
| Dependencies | sklearn, pandas_ta | Complex chain (micromole→pycurity→squirl→falcon) |
| Import | `from mindot import OwlModel` | Requires full dependency chain |
| Status | ✅ Working | ❌ Import fails |

## Next Steps
- Add more technical indicators (ATR, ADX, Stochastic)
- Implement time-series forecasting
- Add auto-selection of best method based on data characteristics
- Integrate with senbot for agent decision-making
- Explore learning from past decisions

---
*Last updated: 2026-03-06*
