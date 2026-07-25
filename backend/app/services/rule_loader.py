from __future__ import annotations

import os
import yaml

from functools import lru_cache
from pathlib import Path

from app.services.rule_models import DetectionRule


class RuleLoadError(Exception):
    """
        Raised when the detection rule pack fails to load or validate
    """


def find_detections_dir() -> Path:
    """
        Locate the /detections directory
    """

    override = os.getenv("DETECTIONS_DIR")
    if override:
        return Path(override)

    for parent in Path(__file__).resolve().parents:
        candidate = parent / "detections"
        if candidate.is_dir():
            return candidate

    raise RuleLoadError(
        "Could not locate a 'detections' directory. Set the DETECTIONS_DIR environment variable"
    )


@lru_cache(maxsize= 1)
def load_rules() -> dict[str, DetectionRule]:
    """
        Parse and validate every *.yml file in the detections directory
    """

    directory = find_detections_dir()
    rules: dict[str, DetectionRule] = {}
    errors: list[str] = []

    yaml_files = sorted(directory.glob("*.yml"))
    if not yaml_files:
        raise RuleLoadError(f"No rule files (*.yml) found in {directory}")

    for path in yaml_files:
        try:
            raw = yaml.safe_load(path.read_text(encoding= "utf-8"))
            rule = DetectionRule(**raw)
        except Exception as exc:
            errors.append(f"{path.name}: {exc}")
            continue

        if rule.id in rules:
            errors.append(f"{path.name}: duplicate rule id {rule.id}")
            continue

        rules[rule.id] = rule

    if errors:
        raise RuleLoadError("Invalid detection rule pack:\n  " + "\n  ".join(errors))

    return rules


def get_rule(rule_id: str) -> DetectionRule:
    return load_rules()[rule_id]


def rule_alert_fields(rule_id: str) -> dict:
    """
        Common alert fields sourced from the rule pack
    """

    rule = get_rule(rule_id)
    return {
        "rule_id":rule.id,
        "rule_name": rule.name,
        "severity": rule.severity,
        "mitre_technique_id": rule.mitre.technique_id,
        "mitre_technique_name": rule.mitre.technique_name
    }