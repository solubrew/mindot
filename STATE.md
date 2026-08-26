# MindOT State

## Overview
MindOT is the decision engine for the agent system, providing structured reasoning for complex trade-offs using Owl and Metrologic integrations.

## Branch Status
- **gamma**: `f2a2e0e` 
- **morg-ws**: `xxxxxxxx` (ahead of gamma with new integrations)

## Dependencies

### Python Packages (in tuh venv)
- sklearn
- pandas
- pandas_ta
- numpy
- micromole (for data storage)

### Dependency Chain
```
sklearn → owl → micromole → pycurity → squirl → falcon
                ↓
      (data storage for large datasets + results)
```

## Recent Changes (morg-ws)

### New Modules Added

#### 1. owl.py
- **OwlModel**: Evaluation metrics (AUC, LogLoss, Accuracy)
- **OwlFeatureAnalysis**: PCA and t-SNE for feature analysis
- **OwlMethod**: Data-driven option weighting
- **micromole integration**: Stores evaluation results for later retrieval

#### 2. metrologic.py
- **MetrologicModel**: Technical indicators (SMA, EMA, RSI, MACD, Bollinger Bands, ADX)
- **TrendSignal**: Trend direction, strength, confidence
- **MetrologicMethod**: Time-series analysis
- **StatisticalAnalyzer**: Basic statistics (mean, std, CV, etc.)
- **micromole integration**: Stores indicator results and trend analysis

#### 3. advanced.py
- **AdvancedDecisionMethod**: Combines Owl + Metrologic
- **EnsembleDecisionMethod**: Multi-method voting strategies (weighted, majority, unanimous, strongest)
- **DecisionAnalyzer**: Full analysis using all methods
- **micromole integration**: Stores voting history

### Key Features

1. **micromole Integration**
   - All models can store results to micromole MicroStash
   - Automatic caching with `_store_to_micromole()`
   - Retrieval via `get_stored_result()`, `get_stored()`

2. **Owl Capabilities**
   - Evaluate model predictions with AUC, LogLoss, Accuracy
   - PCA for dimensionality reduction
   - t-SNE for visualization
   - Weight options by historical performance

3. **Metrologic Capabilities**
   - Technical indicators: SMA, EMA, RSI, MACD, Bollinger Bands, ADX
   - Trend analysis: uptrend, downtrend, sideways
   - Signal generation: BUY, SELL, HOLD
   - Statistical computations

4. **Advanced Methods**
   - Combined Owl + Metrologic evaluation
   - Ensemble voting with multiple strategies
   - Full decision analysis

## Integration Points

### With SenBot
- MindOT tool registered in senbot/agent/tools/mindot.py
- Used for importance evaluation and auto-move-forward decisions

### With AXN
- AxnTool can use MindOT for importance hints
- WiggumTool uses MindOT for suitability evaluation

## Usage Example

```python
from mindot import OwlModel, MetrologicModel, AdvancedDecisionMethod
import numpy as np
import pandas as pd

# Owl: Evaluate options by performance
owl = OwlModel()
y_true = np.array([0, 0, 1, 1, 0, 1])
y_pred_proba = np.array([[0.9, 0.1], [0.8, 0.2], [0.3, 0.7], [0.2, 0.8], [0.7, 0.3], [0.4, 0.6]])
result = owl.evaluate(y_true, np.argmax(y_pred_proba, axis=1), y_pred_proba)

# Metrologic: Analyze trend
meta = MetrologicModel()
data = pd.DataFrame({'close': [...], 'high': [...], 'low': [...], 'volume': [...]})
trend = meta.analyze_trend(data)

# Advanced: Combine both
advanced = AdvancedDecisionMethod()
result = advanced.evaluate_with_context(options, performance_data, trend_data=data)
```

## Test Results

```
✅ OwlModel: AUC=1.000, LogLoss=0.330, Accuracy=0.750
✅ OwlFeatureAnalysis: PCA shape=(50, 3)
✅ OwlMethod: weights calculated correctly
✅ MetrologicModel: RSI mean=41.42
✅ Trend analysis: direction=downtrend, strength=0.67
✅ Signals: SELL
✅ StatisticalAnalyzer: mean=87.19, std=9.24
✅ AdvancedDecisionMethod: recommended=option_a, confidence=0.41
✅ EnsembleDecisionMethod: winner=option_a, method=weighted
✅ DecisionAnalyzer: methods_used=['owl', 'metrologic', 'advanced']
✅ micromole storage: results stored and retrieved successfully
```

## Next Steps

1. Integrate with senbot (MindOT tool updates)
2. Integrate with AXN tool for importance evaluation
3. Add more Owl metrics
4. Add Metrologic predictive models

---

Last Updated: 2026-03-06
