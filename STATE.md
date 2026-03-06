# MindOT State

## Overview
MindOT (Mind of Theseus) is a decision engine framework for structured reasoning about complex trade-offs.

## Branch Status
- **gamma**: f2a2e0e
- **morg-ws**: f2a2e0e (synced)

## Recent Updates (morg-ws)
- Added Owl integration module (`mindot/integration/owl.py`)
- Added Metrologic integration module (`mindot/integration/metrologic.py`)
- Added Advanced decision methods (`mindot/integration/advanced.py`)
- Updated exports in `__init__.py`

## Architecture

### Core Components
| Component | Description |
|-----------|-------------|
| `Engine` | Main decision engine that coordinates methods and models |
| `Decision` | Represents a decision result with outcome, confidence, explanation |
| `Method` | Abstract base class for decision-making methods |
| `Model` | Abstract base class for data/prediction models |

### Integration Modules

#### Owl Integration (`owl.py`)
- **OwlModel**: ML evaluation capabilities - AUC, LogLoss, accuracy
- **OwlMethod**: Data-driven option weighting based on performance metrics
- **OwlFeatureAnalysis**: PCA and t-SNE for dimensionality reduction

#### Metrologic Integration (`metrologic.py`)
- **MetrologicModel**: Technical analysis - SMA, EMA, RSI, MACD, Bollinger Bands
- **MetrologicMethod**: Trend-aware decision making with trading signals
- **StatisticalAnalyzer**: Statistical computations for decisions

#### Advanced Methods (`advanced.py`)
- **AdvancedDecisionModel**: Combined Owl + Metrologic capabilities
- **AdvancedDecisionMethod**: Unified analysis using statistical + technical methods
- **EnsembleDecisionMethod**: Weighted voting across multiple methods

### Key Capabilities

1. **Option Evaluation**: Rank and weight options using multiple strategies
2. **Performance Metrics**: Calculate AUC, LogLoss, accuracy from evaluation data
3. **Technical Analysis**: SMA, EMA, RSI, MACD, Bollinger Bands for time-series
4. **Trend Detection**: Identify bullish/bearish trends with strength
5. **Signal Generation**: Generate BUY/SELL signals from indicators
6. **Feature Analysis**: PCA and t-SNE for dimensionality reduction
7. **Statistical Analysis**: Mean, median, std, percentiles, CV
8. **Ensemble Methods**: Combine multiple methods with weighted voting

## Dependencies
- numpy (for calculations)
- sklearn (for metrics, PCA, t-SNE)

## Usage Examples

### Owl Evaluation
```python
from mindot import OwlModel, OwlMethod

model = OwlModel('evaluator')
model.set_evaluation_data({
    'actual': [0, 1, 0, 1],
    'predicted': [0, 1, 0, 0],
    'probabilities': [0.2, 0.8, 0.3, 0.6]
})
metrics = model._get_all_metrics()
# {'auc': 1.0, 'logloss': 0.32, 'accuracy': 0.75}
```

### Metrologic Technical Analysis
```python
from mindot import MetrologicModel, MetrologicMethod

model = MetrologicModel('analyzer')
model.set_price_data({
    'close': [100, 102, 101, 103, 105, ...]
})
indicators = model.predict({'query': 'calculate_indicators'})
signals = model.generate_signals()
```

### Advanced Combined Decision
```python
from mindot import AdvancedDecisionMethod

method = AdvancedDecisionMethod('advanced')
decision = method.evaluate({
    'options': options,
    'evaluation_data': eval_data,
    'price_data': price_data
})
```

## Integration Status

| Component | Status | Notes |
|-----------|--------|-------|
| Core (Engine, Decision, Method, Model) | ✅ Stable | Base framework |
| Glain Integration | ✅ Implemented | Query-based context |
| Senbot Tool | ✅ Implemented | Agent integration |
| Owl Integration | ✅ New | ML/evaluation |
| Metrologic Integration | ✅ New | Technical analysis |
| Advanced Methods | ✅ New | Combined capabilities |
| Ensemble Methods | ✅ New | Multi-method voting |

## Testing
All new integrations tested and working:
- ✅ Owl metrics calculation
- ✅ Option ranking with features
- ✅ Metrologic indicators (RSI, MACD, Bollinger)
- ✅ Trend detection
- ✅ Signal generation
- ✅ Advanced combined decisions
- ✅ Ensemble voting

## Next Steps
- Add more technical indicators
- Implement time-series forecasting
- Add auto-selection of best method
- Explore learning from past decisions

---
*Last updated: 2026-03-06*
