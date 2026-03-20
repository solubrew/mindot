# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
"""
---
<(META)>:
	docid:
	name:
	description: >
	    MindOT SenBot Tool - Enhanced with Owl and Metrologic integration.
	version: 0.0.0.0.0.0
	authority: filesystem
	security: seclvl2
	<(WT)>: -32
"""
# -*- coding: utf-8 -*
# ======================================Standard Library Modules======================================================||
from os.path import abspath, dirname, join
import datetime as dt
import json
from typing import Any, Dict, List, Optional
# ======================================3rd Party Library Modules=====================================================||
from loguru import logger

# ======================================Solutions Brewer Library Modules==============================================||
from condor import condor
from ogma.logma import Logma

from senbot.agent.tools.base import Tool
SENBOT_AVAILABLE = True

# Import from core using absolute import
from mindot.core import Engine, Decision, Method
from mindot.owl import OwlMethod, OwlModel, OwlFeatureAnalysis
from mindot.metrologic import MetrologicMethod, MetrologicModel, StatisticalAnalyzer
from mindot.advanced import AdvancedDecisionMethod, EnsembleDecisionMethod

# ====================================================================================================================||
here = join(dirname(__file__), '')  # ||
log = True
logma = Logma(__name__)

# ====================================================================================================================||
pxcfg = join(here, '_data_', '.yaml')




class MindOTTool(Tool):
    """
    A SenBot Tool that exposes MindOT decision making capabilities to agents.
    
    Enhanced with:
    - Owl integration for data-driven evaluation (AUC, LogLoss, PCA)
    - Metrologic integration for technical analysis (RSI, MACD, Bollinger)
    - Advanced decision methods combining Owl + Metrologic
    """
    
    def __init__(
        self,
        engine: Optional[Engine] = None,
        enable_owl: bool = True,
        enable_metrologic: bool = True,
        enable_advanced: bool = True,
    ):
        # Create engine with enhanced methods
        if engine is None:
            engine = self._create_enhanced_engine(
                enable_owl=enable_owl,
                enable_metrologic=enable_metrologic,
                enable_advanced=enable_advanced,
            )
        
        self._engine = engine
        self._enable_owl = enable_owl
        self._enable_metrologic = enable_metrologic
        self._enable_advanced = enable_advanced
        
        super().__init__()

    def _create_enhanced_engine(
        self,
        enable_owl: bool = True,
        enable_metrologic: bool = True,
        enable_advanced: bool = True,
    ) -> Engine:
        """
        Create an engine with Owl, Metrologic, and Advanced methods registered.
        """
        engine = Engine()
        
        if enable_owl:
            # Add Owl methods for data-driven evaluation
            owl_model = OwlModel()
            owl_method = OwlMethod(name="owl_evaluation", models=[owl_model])
            engine.add_method(owl_method)
            
            # Add Owl feature analysis method
            owl_feature_method = OwlMethod(name="owl_features", models=[OwlModel()])
            owl_feature_method._is_feature_analysis = True
            engine.add_method(owl_feature_method)
            logger.info("MindOT: Owl methods registered")
        
        if enable_metrologic:
            # Add Metrologic methods for technical analysis
            metrologic_model = MetrologicModel()
            metrologic_method = MetrologicMethod(name="metrologic_indicators", models=[metrologic_model])
            engine.add_method(metrologic_method)
            
            # Add Statistical analyzer method
            stats_method = MetrologicMethod(name="statistical_analysis", models=[MetrologicModel()])
            stats_method._is_statistical = True
            engine.add_method(stats_method)
            logger.info("MindOT: Metrologic methods registered")
        
        if enable_advanced:
            # Add Advanced decision method combining Owl + Metrologic
            advanced_method = AdvancedDecisionMethod()
            engine.add_method(advanced_method)
            
            # Add Ensemble decision method
            ensemble_method = EnsembleDecisionMethod()
            engine.add_method(ensemble_method)
            logger.info("MindOT: Advanced methods registered")
        
        return engine

    @property
    def name(self) -> str:
        return "mindot"

    @property
    def description(self) -> str:
        return (
            "Make complex decisions using multi-criteria analysis, data-driven evaluation (Owl), "
            "technical analysis (Metrologic), or advanced ensemble methods. "
            "Context should contain the decision parameters. "
            "Supports targets: importance_evaluation, tool_suitability, task_decomposition, "
            "owl_evaluation, metrologic_indicators, advanced_decision, ensemble_vote"
        )

    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "context": {
                    "type": "object",
                    "description": (
                        "Decision context containing: target (str), content/task (str), "
                        "criteria (list of {name, weight, description}), "
                        "options (list of {name, description}), "
                        "data (optional historical data for Owl), "
                        "timeseries (optional time series for Metrologic)"
                    )
                },
                "method": {
                    "type": "string",
                    "description": (
                        "Specific method to use: owl_evaluation, owl_features, "
                        "metrologic_indicators, statistical_analysis, "
                        "advanced_decision, ensemble_vote, or auto (default)"
                    )
                },
                "export_format": {
                    "type": "string",
                    "description": "Export format: json, csv, or pdf (optional)"
                }
            },
            "required": ["context"]
        }

    async def execute(
        self,
        context: Dict[str, Any],
        method: Optional[str] = None,
        export_format: Optional[str] = None,
        **kwargs: Any
    ) -> str:
        """
        Executes MindOT engine with provided context.
        
        Args:
            context: Decision context with target, criteria, options, etc.
            method: Optional specific method name
            export_format: Optional export format (json, csv, pdf)
        
        Returns:
            JSON string with decision results
        """
        try:
            target = context.get("target", "general_decision")
            
            # Route to appropriate method based on target or specified method
            selected_method = method or self._infer_method(target)
            
            if selected_method and selected_method != "auto":
                decisions = self._execute_method(selected_method, context)
            else:
                # Auto mode: let engine decide
                decisions = self._engine.decide(context)

            if not decisions:
                return json.dumps({"error": "No decisions were reached."})

            # Format decisions for the agent
            results = []
            for d in decisions:
                result = {
                    "outcome": d.outcome,
                    "confidence": d.confidence,
                    "explanation": d.explanation,
                    "reasoning": d.reasoning,
                    "metadata": d.metadata,
                }
                
                # Include Owl/Metrologic results if available
                if hasattr(d, 'owl_result'):
                    result["owl_result"] = d.owl_result
                if hasattr(d, 'metrologic_result'):
                    result["metrologic_result"] = d.metrologic_result
                if hasattr(d, 'stats_result'):
                    result["stats_result"] = d.stats_result
                
                results.append(result)

            # Handle export format
            if export_format:
                return self._format_export(results, export_format)
            
            return json.dumps(results, indent=2)

        except Exception as e:
            logger.error("MindOT execution error: {}", e)
            return json.dumps({"error": str(e)})

    def _infer_method(self, target: str) -> str:
        """Infer the best method based on the target type."""
        target_lower = target.lower()
        
        if "importance" in target_lower or "suitability" in target_lower:
            return "owl_evaluation"
        elif "indicator" in target_lower or "trend" in target_lower or "technical" in target_lower:
            return "metrologic_indicators"
        elif "statistics" in target_lower or "statistical" in target_lower:
            return "statistical_analysis"
        elif "decomposition" in target_lower or "breakdown" in target_lower:
            return "advanced_decision"
        elif "ensemble" in target_lower or "vote" in target_lower:
            return "ensemble_vote"
        else:
            return "advanced_decision"  # Default to most capable

    def _execute_method(self, method_name: str, context: Dict[str, Any]) -> List[Decision]:
        """Execute a specific method by name."""
        # Find the method
        selected_methods = [m for m in self._engine.methods if m.name == method_name]
        
        if not selected_methods:
            # Try to find by checking attributes
            for m in self._engine.methods:
                if hasattr(m, '_is_feature_analysis') and method_name == "owl_features":
                    selected_methods = [m]
                    break
                elif hasattr(m, '_is_statistical') and method_name == "statistical_analysis":
                    selected_methods = [m]
                    break
        
        if not selected_methods:
            logger.warning(f"Method '{method_name}' not found, using auto")
            return self._engine.decide(context)
        
        # Temporarily use only this method
        original_methods = self._engine.methods.copy()
        self._engine.methods = selected_methods
        decisions = self._engine.decide(context)
        self._engine.methods = original_methods
        
        return decisions

    def _format_export(self, results: List[Dict], format: str) -> str:
        """Format results for export."""
        if format == "json":
            return json.dumps(results, indent=2)
        elif format == "csv":
            # Simple CSV conversion
            if not results:
                return ""
            headers = list(results[0].keys())
            lines = [",".join(headers)]
            for r in results:
                lines.append(",".join(str(r.get(h, "")) for h in headers))
            return "\n".join(lines)
        elif format == "pdf":
            # For PDF, return a summary that could be rendered
            summary = ["# MindOT Decision Report", ""]
            for i, r in enumerate(results, 1):
                summary.append(f"## Decision {i}")
                summary.append(f"**Outcome:** {r.get('outcome')}")
                summary.append(f"**Confidence:** {r.get('confidence', 0):.2%}")
                summary.append(f"**Explanation:** {r.get('explanation', 'N/A')}")
                summary.append("")
            return "\n".join(summary)
        else:
            return json.dumps(results, indent=2)

    def get_available_methods(self) -> List[str]:
        """Get list of available method names."""
        return [m.name for m in self._engine.methods]

    def get_capabilities(self) -> Dict[str, Any]:
        """Get tool capabilities."""
        return {
            "name": self.name,
            "description": self.description,
            "methods": self.get_available_methods(),
            "owl_enabled": self._enable_owl,
            "metrologic_enabled": self._enable_metrologic,
            "advanced_enabled": self._enable_advanced,
            "supports": {
                "importance_evaluation": self._enable_owl,
                "tool_suitability": self._enable_owl,
                "technical_analysis": self._enable_metrologic,
                "trend_detection": self._enable_metrologic,
                "statistical_analysis": self._enable_metrologic,
                "advanced_decision": self._enable_advanced,
                "ensemble_voting": self._enable_advanced,
            }
        }
# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
