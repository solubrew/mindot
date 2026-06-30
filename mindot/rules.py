# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
"""
---
<(META)>:
        docid:
        name:
        description: >
                Enhanced Trigger Engine for LadyOL - Dual Source Support.
        Supports loading trigger rules from:
        1. YAML config file (static rules)
        2. Glain knowledge base (dynamic rules - can be added by agent)
        Config rules take precedence over Glain rules on conflict.

        version: 0.0.0.0.0.0
        authority: filesystem
        security: seclvl2
        <(WT)>: -32
"""

# -*- coding: utf-8 -*
# ======================================Standard Library Modules======================================================||
from __future__ import annotations
from os.path import abspath, dirname, join
import datetime as dt
from typing import Dict, Any, List, Optional, Callable
import datetime as dt
import re
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any, Optional
import yaml

# ======================================3rd Party Library Modules=====================================================||

# ======================================Solutions Brewer Library Modules==============================================||
from kahndor import kahndor
from kahndor.logma import Logma
from mindot.mindot import Method, Decision

# ====================================================================================================================||
here = join(dirname(__file__), "")  # ||
log = True
logma = Logma(__name__)

# ====================================================================================================================||
pxcfg = join(here, "_data_", ".yaml")


class RuleEngine(Method):
    """
    A simple rule engine integration. Rules can be defined as condition-action pairs.
    """

    def __init__(self, name: str, rules: List[Dict[str, Any]] = None):
        super().__init__(name)
        self.rules = rules or []

    def evaluate(self, context: Dict[str, Any]) -> Decision:
        """
        Rules: [{"condition": Callable(context) -> bool, "outcome": Any, "reason": str}]
        """
        fired_rules = []
        for rule in self.rules:
            condition = rule.get("condition")
            if condition and condition(context):
                fired_rules.append(rule)

        if not fired_rules:
            return Decision(outcome=None, confidence=0.0, explanation="No rules fired.")

        # For simplicity, pick the first fired rule
        best_rule = fired_rules[0]
        explanation = best_rule.get("reason", "Rule fired.")

        return Decision(
            outcome=best_rule.get("outcome"),
            confidence=1.0,  # Rules are absolute
            explanation=explanation,
            reasoning={"fired_rules": [r.get("reason") for r in fired_rules]},
        )


@dataclass
class TriggerRule:
    """A single trigger rule with whitelist and blacklist."""

    name: str
    mode: str = "ingest"  # ingest, search, combined
    trigger_on: list[str] = field(default_factory=list)
    blacklist: list[str] = field(default_factory=list)
    action: str = "ingest"  # ingest, block, webhook
    enabled: bool = True
    source: str = "config"  # "config" or "glain"

    def matches(self, text: str, case_sensitive: bool = False) -> tuple[bool, bool]:
        """
        Check if text matches this rule.

        Returns:
            tuple: (should_trigger, should_block)
        """
        if not self.enabled:
            return False, False

        text_to_check = text if case_sensitive else text.lower()

        # Check whitelist (trigger_on patterns)
        whitelist_match = False
        for pattern in self.trigger_on:
            pattern_check = pattern if case_sensitive else pattern.lower()

            # Support regex patterns (prefix with "regex:")
            if pattern_check.startswith("regex:"):
                try:
                    if re.search(
                        pattern_check[6:],
                        text,
                        re.IGNORECASE if not case_sensitive else 0,
                    ):
                        whitelist_match = True
                        break
                except re.error:
                    logger.warning(f"Invalid regex pattern: {pattern}")
            else:
                if pattern_check in text_to_check:
                    whitelist_match = True
                    break

        if not whitelist_match:
            return False, False

        # Check blacklist
        blacklist_match = False
        for pattern in self.blacklist:
            pattern_check = pattern if case_sensitive else pattern.lower()

            if pattern_check.startswith("regex:"):
                try:
                    if re.search(
                        pattern_check[6:],
                        text,
                        re.IGNORECASE if not case_sensitive else 0,
                    ):
                        blacklist_match = True
                        break
                except re.error:
                    logger.warning(f"Invalid regex pattern: {pattern}")
            else:
                if pattern_check in text_to_check:
                    blacklist_match = True
                    break

        # If whitelist matches AND blacklist does NOT match → trigger
        if whitelist_match and not blacklist_match:
            if self.action == "block":
                return False, True
            return True, False

        return False, False

    def to_dict(self) -> dict[str, Any]:
        """Convert rule to dictionary for storage in Glain."""
        return {
            "name": self.name,
            "mode": self.mode,
            "trigger_on": self.trigger_on,
            "blacklist": self.blacklist,
            "action": self.action,
            "enabled": self.enabled,
            "source": self.source,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TriggerRule:
        """Create rule from dictionary loaded from Glain."""
        return cls(
            name=data.get("name", "unnamed"),
            mode=data.get("mode", "ingest"),
            trigger_on=data.get("trigger_on", []),
            blacklist=data.get("blacklist", []),
            action=data.get("action", "ingest"),
            enabled=data.get("enabled", True),
            source=data.get("source", "glain"),
        )


class TriggerEngine:
    """
    Engine for managing and evaluating trigger rules.

    Supports dual-source rules:
    - YAML config file (static rules)
    - Glain knowledge base (dynamic rules - can be added by agent)

    Config rules take precedence over Glain rules on conflict.
    """

    # Special document ID for storing rules in Glain
    GLAIN_RULES_DOC_ID = "ladyol_trigger_rules"

    def __init__(
        self,
        config_path: Optional[str] = None,
        glain_engine: Optional["ContextEngine"] = None,
    ):
        self.rules: list[TriggerRule] = []
        self._config_rules: list[TriggerRule] = []
        self._glain_rules: list[TriggerRule] = []
        self._ingest_rules: list[TriggerRule] = []
        self._search_rules: list[TriggerRule] = []

        # Store Glain engine for dynamic rule loading
        self._glain = glain_engine

        # Load config rules first
        if config_path:
            self.load_config(config_path)

    def set_glain_engine(self, glain_engine: "ContextEngine") -> None:
        """Set or update the Glain engine for dynamic rule loading."""
        self._glain = glain_engine
        # Reload rules from Glain if we have rules loaded
        if self._glain:
            self._load_rules_from_glain()

    def load_config(self, config_path: str) -> None:
        """Load trigger rules from YAML config file."""
        path = Path(config_path)

        if not path.exists():
            logger.warning(f"Trigger config not found: {config_path}")
            return

        with open(path, "r") as f:
            data = yaml.safe_load(f) or {}

        rules_data = data.get("rules", [])

        for rule_data in rules_data:
            rule = TriggerRule(
                name=rule_data.get("name", "unnamed"),
                mode=rule_data.get("mode", "ingest"),
                trigger_on=rule_data.get("trigger_on", []),
                blacklist=rule_data.get("blacklist", []),
                action=rule_data.get("action", "ingest"),
                enabled=rule_data.get("enabled", True),
                source="config",
            )
            self._add_rule_internal(rule, is_config=True)

        logma.info(f"Loaded {len(self._config_rules)} trigger rules from {config_path}")

    def _load_rules_from_glain(self) -> None:
        """Load trigger rules from Glain knowledge base."""
        if not self._glain:
            logger.debug("No Glain engine configured, skipping Glain rule loading")
            return

        try:
            # Query Glain for trigger rules document
            result = self._glain.query(
                "ladyol trigger rules configuration",
                use_hybrid=True,
            )

            # Parse rules from Glain result
            # The rules are stored as a structured document
            glain_rules = self._parse_glain_rules(result)

            for rule in glain_rules:
                self._add_rule_internal(rule, is_config=False)

            logma.info(f"Loaded {len(glain_rules)} trigger rules from Glain")

        except (ValueError, KeyError, TypeError) as e:
            logger.warning(f"Failed to load rules from Glain: {e}")

    def _parse_glain_rules(self, glain_result: Any) -> list[TriggerRule]:
        """Parse trigger rules from Glain query result."""
        rules = []

        # Convert result to string for parsing
        result_str = str(glain_result)

        # Look for rule patterns in the result
        # Format expected: YAML-like or JSON-like structure
        import json

        # Try to extract JSON from result
        try:
            # Look for JSON block in result
            if "{" in result_str:
                start = result_str.find("{")
                end = result_str.rfind("}") + 1
                if start >= 0 and end > start:
                    json_str = result_str[start:end]
                    data = json.loads(json_str)
                    if "rules" in data:
                        for rule_data in data["rules"]:
                            rules.append(TriggerRule.from_dict(rule_data))
        except (json.JSONDecodeError, ValueError, KeyError, TypeError):
            pass

        # Also check for YAML-like format with "name:" patterns
        if not rules:
            try:
                lines = result_str.split("\n")
                current_rule = {}
                in_rule = False

                for line in lines:
                    if line.strip().startswith("name:"):
                        if current_rule and "name" in current_rule:
                            rules.append(TriggerRule.from_dict(current_rule))
                        current_rule = {}
                        in_rule = True

                    if in_rule:
                        if ":" in line:
                            key, _, value = line.partition(":")
                            key = key.strip()
                            value = value.strip()

                            if key == "name":
                                current_rule["name"] = value
                            elif key == "mode":
                                current_rule["mode"] = value
                            elif key == "trigger_on":
                                current_rule["trigger_on"] = [v.strip() for v in value.split(",")] if value else []
                            elif key == "blacklist":
                                current_rule["blacklist"] = [v.strip() for v in value.split(",")] if value else []
                            elif key == "action":
                                current_rule["action"] = value
                            elif key == "enabled":
                                current_rule["enabled"] = value.lower() in (
                                    "true",
                                    "1",
                                    "yes",
                                )

                # Don't forget last rule
                if current_rule and "name" in current_rule:
                    rules.append(TriggerRule.from_dict(current_rule))

            except (ValueError, json.JSONDecodeError, KeyError, TypeError) as e:
                logger.warning(f"Failed to parse YAML-like rules from Glain: {e}")

        return rules

    def _add_rule_internal(self, rule: TriggerRule, is_config: bool = False) -> None:
        """Internal method to add rule and categorize it."""
        # Check if rule with same name already exists
        existing_idx = None
        for i, existing in enumerate(self.rules):
            if existing.name == rule.name:
                existing_idx = i
                # Config rules take precedence
                if is_config or existing.source == "config":
                    # Skip adding, config wins
                    if is_config and existing.source == "glain":
                        # Replace glain rule with config rule
                        self.rules[i] = rule
                        existing_idx = None  # Will be re-added below
                break

        if existing_idx is None:
            self.rules.append(rule)

        # Categorize by source
        if is_config:
            # Remove from glain_rules if exists
            self._glain_rules = [r for r in self._glain_rules if r.name != rule.name]
            if rule not in self._config_rules:
                self._config_rules.append(rule)
        else:
            if rule not in self._glain_rules:
                self._glain_rules.append(rule)

        # Categorize by mode
        self._rebuild_mode_indexes()

    def _rebuild_mode_indexes(self) -> None:
        """Rebuild the mode-specific rule indexes."""
        self._ingest_rules = []
        self._search_rules = []

        for rule in self.rules:
            if not rule.enabled:
                continue
            if rule.mode in ("ingest", "combined"):
                self._ingest_rules.append(rule)
            if rule.mode in ("search", "combined"):
                self._search_rules.append(rule)

    def add_rule(self, rule: TriggerRule) -> None:
        """Add a trigger rule to the engine (alias for backward compatibility)."""
        self.add_rule_to_engine(rule)

    def add_rule_to_engine(self, rule: TriggerRule, persist_to_glain: bool = False) -> bool:
        """
        Add a trigger rule to the engine.

        Args:
            rule: The trigger rule to add
            persist_to_glain: If True, persist the rule to Glain for future sessions

        Returns:
            True if rule was added successfully
        """
        self._add_rule_internal(rule, is_config=False)

        if persist_to_glain and self._glain:
            return self._persist_rule_to_glain(rule)

        return True

    def add_rule_to_glain(self, rule: TriggerRule) -> bool:
        """
        Add a rule to Glain for persistence across sessions.

        This is the method agents can call as a tool to add new trigger rules.

        Args:
            rule: The trigger rule to add to Glain

        Returns:
            True if rule was persisted successfully
        """
        if not self._glain:
            logger.warning("No Glain engine configured, cannot persist rule")
            return False

        return self._persist_rule_to_glain(rule)

    def _persist_rule_to_glain(self, rule: TriggerRule) -> bool:
        """Persist a rule to Glain."""
        try:
            # Get existing rules from Glain
            existing_rules = self._get_all_glain_rules()

            # Update or add the new rule
            found = False
            for i, existing in enumerate(existing_rules):
                if existing.name == rule.name:
                    existing_rules[i] = rule
                    found = True
                    break

            if not found:
                existing_rules.append(rule)

            # Serialize and store in Glain
            rules_data = {"rules": [r.to_dict() for r in existing_rules]}

            import json

            rules_json = json.dumps(rules_data, indent=2)

            # Add to Glain with special metadata
            self._glain.add_context(
                text=rules_json,
                metadata={
                    "type": "ladyol_trigger_rules",
                    "doc_id": self.GLAIN_RULES_DOC_ID,
                    "rule_count": len(existing_rules),
                },
            )

            logma.info(f"Persisted trigger rule '{rule.name}' to Glain")
            return True

        except (ValueError, KeyError, TypeError) as e:
            logger.error(f"Failed to persist rule to Glain: {e}")
            return False

    def _get_all_glain_rules(self) -> list[TriggerRule]:
        """Get all rules currently stored in Glain."""
        if not self._glain:
            return []

        try:
            result = self._glain.query(
                f"type:ladyol_trigger_rules doc_id:{self.GLAIN_RULES_DOC_ID}",
                use_hybrid=True,
            )
            return self._parse_glain_rules(result)
        except (ValueError, TypeError):
            return []

    def remove_rule_from_glain(self, rule_name: str) -> bool:
        """
        Remove a rule from Glain.

        Args:
            rule_name: Name of the rule to remove

        Returns:
            True if rule was removed successfully
        """
        if not self._glain:
            return False

        try:
            existing_rules = self._get_all_glain_rules()
            existing_rules = [r for r in existing_rules if r.name != rule_name]

            # Update Glain
            rules_data = {"rules": [r.to_dict() for r in existing_rules]}

            import json

            rules_json = json.dumps(rules_data, indent=2)

            self._glain.add_context(
                text=rules_json,
                metadata={
                    "type": "ladyol_trigger_rules",
                    "doc_id": self.GLAIN_RULES_DOC_ID,
                    "rule_count": len(existing_rules),
                },
            )

            # Also remove from memory
            self.rules = [r for r in self.rules if r.name != rule_name]
            self._glain_rules = [r for r in self._glain_rules if r.name != rule_name]
            self._rebuild_mode_indexes()

            return True

        except (ValueError, TypeError) as e:
            logger.error(f"Failed to remove rule from Glain: {e}")
            return False

    def reload_glain_rules(self) -> int:
        """
        Reload rules from Glain.

        Returns:
            Number of rules loaded from Glain
        """
        # Clear Glain rules
        self._glain_rules = []
        self.rules = self._config_rules.copy()

        # Reload from Glain
        self._load_rules_from_glain()

        return len(self._glain_rules)

    def check_ingest(self, text: str) -> tuple[bool, Optional[str]]:
        """
        Check if text should trigger ingestion.

        Returns:
            tuple: (should_ingest, triggered_rule_name)
        """
        for rule in self._ingest_rules:
            should_trigger, should_block = rule.matches(text)
            if should_trigger:
                logma.info(f"Triggered ingest rule: {rule.name} (source: {rule.source})")
                return True, rule.name
            if should_block:
                logma.info(f"Blocked by rule: {rule.name} (source: {rule.source})")
                return False, None

        return False, None

    def check_search(self, text: str) -> tuple[bool, Optional[str]]:
        """
        Check if text should trigger context search.

        Returns:
            tuple: (should_search, triggered_rule_name)
        """
        for rule in self._search_rules:
            should_trigger, should_block = rule.matches(text)
            if should_trigger:
                logma.info(f"Triggered search rule: {rule.name} (source: {rule.source})")
                return True, rule.name
            if should_block:
                logma.info(f"Blocked by rule: {rule.name} (source: {rule.source})")
                return False, None

        return False, None

    def check(self, text: str, mode: str = "ingest") -> tuple[bool, Optional[str]]:
        """
        Check text against rules for specific mode.

        Args:
            text: Text to check
            mode: "ingest", "search", or "combined"

        Returns:
            tuple: (should_trigger, triggered_rule_name)
        """
        if mode in ("ingest", "combined"):
            return self.check_ingest(text)
        elif mode == "search":
            return self.check_search(text)
        else:
            return False, None

    def get_active_rules(self, mode: Optional[str] = None, source: Optional[str] = None) -> list[TriggerRule]:
        """
        Get list of active rules, optionally filtered by mode and/or source.

        Args:
            mode: Filter by mode ("ingest", "search", "combined")
            source: Filter by source ("config", "glain")

        Returns:
            List of matching TriggerRule objects
        """
        rules = self.rules

        if mode == "ingest":
            rules = self._ingest_rules
        elif mode == "search":
            rules = self._search_rules

        if source:
            rules = [r for r in rules if r.source == source]

        return rules.copy()

    def get_rules_summary(self) -> dict[str, Any]:
        """Get a summary of all rules."""
        return {
            "total_rules": len(self.rules),
            "config_rules": len(self._config_rules),
            "glain_rules": len(self._glain_rules),
            "ingest_rules": len(self._ingest_rules),
            "search_rules": len(self._search_rules),
            "enabled_rules": len([r for r in self.rules if r.enabled]),
            "rules": [
                {
                    "name": r.name,
                    "mode": r.mode,
                    "source": r.source,
                    "enabled": r.enabled,
                    "trigger_on": r.trigger_on,
                }
                for r in self.rules
            ],
        }

    def enable_rule(self, name: str) -> bool:
        """Enable a rule by name."""
        for rule in self.rules:
            if rule.name == name:
                rule.enabled = True
                self._rebuild_mode_indexes()
                return True
        return False

    def disable_rule(self, name: str) -> bool:
        """Disable a rule by name."""
        for rule in self.rules:
            if rule.name == name:
                rule.enabled = False
                self._rebuild_mode_indexes()
                return True
        return False

    def toggle_rule(self, name: str) -> bool:
        """Toggle a rule's enabled state by name."""
        for rule in self.rules:
            if rule.name == name:
                rule.enabled = not rule.enabled
                self._rebuild_mode_indexes()
                return True
        return False


# Default config path
DEFAULT_CONFIG_PATH = Path(__file__).parent.parent.parent / "config" / "triggers.yaml"


def get_trigger_engine(
    config_path: Optional[str] = None,
    glain_engine: Optional["ContextEngine"] = None,
) -> TriggerEngine:
    """
    Get a configured TriggerEngine instance.

    Args:
        config_path: Optional path to YAML config file
        glain_engine: Optional Glain engine for dynamic rule loading

    Returns:
        Configured TriggerEngine instance
    """
    if config_path is None:
        config_path = str(DEFAULT_CONFIG_PATH)
    return TriggerEngine(config_path, glain_engine=glain_engine)


# Convenience function for creating rules (for agent tool use)
def create_trigger_rule(
    name: str,
    trigger_on: list[str],
    mode: str = "ingest",
    blacklist: Optional[list[str]] = None,
    action: str = "ingest",
    enabled: bool = True,
) -> TriggerRule:
    """
    Create a new trigger rule.

    This is a convenience function for agents to create rules programmatically.

    Args:
        name: Unique name for the rule
        trigger_on: List of keywords or phrases to trigger on
        mode: "ingest", "search", or "combined"
        blacklist: Optional list of keywords that block triggering
        action: "ingest", "block", or "webhook"
        enabled: Whether the rule is enabled

    Returns:
        New TriggerRule instance
    """
    return TriggerRule(
        name=name,
        mode=mode,
        trigger_on=trigger_on,
        blacklist=blacklist or [],
        action=action,
        enabled=enabled,
        source="glain",  # Created rules are from Glain
    )


__all__ = [
    "TriggerRule",
    "TriggerEngine",
    "get_trigger_engine",
    "create_trigger_rule",
    "DEFAULT_CONFIG_PATH",
]


# Convenience functions for checking triggers (stub implementations)
def check_trigger_ingest(text: str) -> tuple[bool, Optional[str]]:
    """
    Check if text should trigger ingestion.

    This is a convenience function that uses the default trigger engine.

    Args:
        text: Text to check

    Returns:
        tuple: (should_ingest, triggered_rule_name)
    """
    engine = get_trigger_engine()
    return engine.check_ingest(text)


def check_trigger_search(text: str) -> tuple[bool, Optional[str]]:
    """
    Check if text should trigger context search.

    This is a convenience function that uses the default trigger engine.

    Args:
        text: Text to check

    Returns:
        tuple: (should_search, triggered_rule_name)
    """
    engine = get_trigger_engine()
    return engine.check_search(text)


# Trigger integration methods
def check_trigger_ingest(text: str) -> tuple[bool, Optional[str]]:
    """
    Check if text should trigger automatic ingestion.

    Args:
        text: Text to check against trigger rules

    Returns:
        tuple: (should_ingest, triggered_rule_name)
    """
    engine = get_trigger_engine()
    return engine.check_ingest(text)


def check_trigger_search(text: str) -> tuple[bool, Optional[str]]:
    """
    Check if text should trigger context search.

    Args:
        text: Text to check against trigger rules

    Returns:
        tuple: (should_search, triggered_rule_name)
    """
    engine = get_trigger_engine()
    return engine.check_search(text)


# Agent tool functions for managing trigger rules
def add_trigger_rule_to_glain(
    name: str,
    trigger_on: list[str],
    mode: str = "ingest",
    blacklist: Optional[list[str]] = None,
    action: str = "ingest",
    enabled: bool = True,
    glain_engine: Optional[Any] = None,
) -> dict[str, Any]:
    """
    Add a new trigger rule to Glain for persistent storage.

    This function can be called by the agent as a tool to dynamically
    add new trigger rules that will be loaded on future sessions.

    Args:
        name: Unique name for the rule
        trigger_on: List of keywords or phrases to trigger on
        mode: "ingest", "search", or "combined"
        blacklist: Optional list of keywords that block triggering
        action: "ingest", "block", or "webhook"
        enabled: Whether the rule is enabled
        glain_engine: Optional Glain engine (will use default if not provided)

    Returns:
        dict with "success" and "message" keys
    """
    from ladyol.prompts.triggers import create_trigger_rule, TriggerEngine, get_trigger_engine

    # Create the rule
    rule = create_trigger_rule(
        name=name,
        trigger_on=trigger_on,
        mode=mode,
        blacklist=blacklist,
        action=action,
        enabled=enabled,
    )

    # Get or create trigger engine
    if glain_engine:
        engine = get_trigger_engine(glain_engine=glain_engine)
    else:
        engine = get_trigger_engine()

    # Add to Glain
    success = engine.add_rule_to_glain(rule)

    if success:
        return {
            "success": True,
            "message": f"Trigger rule '{name}' added to Glain successfully",
            "rule": rule.to_dict(),
        }
    else:
        return {
            "success": False,
            "message": f"Failed to add trigger rule '{name}' to Glain",
        }


def list_trigger_rules(
    glain_engine: Optional[Any] = None,
    source: Optional[str] = None,
) -> dict[str, Any]:
    """
    List all active trigger rules.

    Args:
        glain_engine: Optional Glain engine (will use default if not provided)
        source: Optional filter by source ("config" or "glain")

    Returns:
        dict with rules summary
    """
    from ladyol.prompts.triggers import get_trigger_engine

    if glain_engine:
        engine = get_trigger_engine(glain_engine=glain_engine)
    else:
        engine = get_trigger_engine()

    return engine.get_rules_summary()


def remove_trigger_rule_from_glain(
    rule_name: str,
    glain_engine: Optional[Any] = None,
) -> dict[str, Any]:
    """
    Remove a trigger rule from Glain.

    Args:
        rule_name: Name of the rule to remove
        glain_engine: Optional Glain engine (will use default if not provided)

    Returns:
        dict with "success" and "message" keys
    """
    from ladyol.prompts.triggers import get_trigger_engine

    if glain_engine:
        engine = get_trigger_engine(glain_engine=glain_engine)
    else:
        engine = get_trigger_engine()

    success = engine.remove_rule_from_glain(rule_name)

    if success:
        return {
            "success": True,
            "message": f"Trigger rule '{rule_name}' removed from Glain successfully",
        }
    else:
        return {
            "success": False,
            "message": f"Failed to remove trigger rule '{rule_name}' from Glain",
        }


def reload_trigger_rules_from_glain(
    glain_engine: Optional[Any] = None,
) -> dict[str, Any]:
    """
    Reload trigger rules from Glain.

    Use this after adding or removing rules to refresh the in-memory cache.

    Args:
        glain_engine: Optional Glain engine (will use default if not provided)

    Returns:
        dict with "success", "message", and "rule_count" keys
    """
    from ladyol.prompts.triggers import get_trigger_engine

    if glain_engine:
        engine = get_trigger_engine(glain_engine=glain_engine)
    else:
        engine = get_trigger_engine()

    count = engine.reload_glain_rules()

    return {
        "success": True,
        "message": f"Reloaded {count} rules from Glain",
        "rule_count": count,
    }


# ====================================================================================================================||

# @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@||
