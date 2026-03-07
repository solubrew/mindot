#!/usr/bin/env python3
"""Test MindOT Owl/Metrologic integration."""

from mindot import (
    OwlModel, OwlMethod, OwlFeatureAnalysis,
    MetrologicModel, MetrologicMethod, StatisticalAnalyzer,
    AdvancedDecisionMethod, EnsembleDecisionMethod
)
print('✅ All imports successful')

import numpy as np

# Test Owl - correct API is y_true, y_pred, y_pred_proba
om = OwlModel()
# Use balanced classes for valid AUC
y_true = np.array([1, 0, 1, 0, 1, 0, 1, 0])
y_pred = np.array([1, 0, 1, 0, 1, 0, 0, 1])
y_pred_proba = np.array([[0.9, 0.1], [0.2, 0.8], [0.8, 0.2], [0.3, 0.7], [0.9, 0.1], [0.1, 0.9], [0.6, 0.4], [0.4, 0.6]])
result = om.evaluate(y_true, y_pred, y_pred_proba)
print(f'✅ Owl evaluation: AUC={result.auc:.3f}, LogLoss={result.log_loss:.3f}, Accuracy={result.accuracy:.3f}')

# Test Metrologic
mm = MetrologicModel()
trend = mm.analyze_trend([1.0, 1.2, 1.1, 1.3, 1.5, 1.4])
print(f'✅ Metrologic trend: {trend.get("trend")}')

# Test StatisticalAnalyzer
sa = StatisticalAnalyzer()
stats = sa.analyze([1.0, 2.0, 3.0, 4.0, 5.0])
print(f'✅ StatisticalAnalyzer: mean={stats.get("mean")}')

# Test AdvancedDecisionMethod
adm = AdvancedDecisionMethod()
decision = adm.decide(
    context={'task': 'test'},
    options=[{'name': 'a'}, {'name': 'b'}],
    criteria=[{'name': 'speed', 'weight': 0.5}]
)
print(f'✅ AdvancedDecisionMethod: best_option={decision.get("best_option")}')

# Test EnsembleDecisionMethod
edm = EnsembleDecisionMethod()
vote = edm.vote(
    methods=['owl', 'metrologic'],
    context={'task': 'test'},
    options=[{'name': 'a'}, {'name': 'b'}]
)
print(f'✅ EnsembleDecisionMethod: winner={vote.get("winner")}')

print('\n✅ All MindOT Owl/Metrologic integrations working!')
