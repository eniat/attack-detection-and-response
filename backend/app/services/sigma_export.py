from __future__ import annotations

import uuid
import yaml

from datetime import date
from pathlib import Path

from app.services.rule_loader import load_rules
from app.services.rule_models import DetectionRule

# Stable namespace
SIGMA_NAMESPACE = uuid.UUID("6f2d1a2e-9c1b-4a7e-9b2a-2f7c9d3e1a55")

SEVERITY_TO_LEVEL = {
    "Low": "low",
    "Medium": "medium",
    "High": "high",
    "Critical": "critical"
}

# Signin sourced rules vs unified audit log sourced rules
SIGNIN_RULES = {"DET-001", "DET-002", "DET-003", "DET-004"}

def _tactic_tag(tactic: str) -> str:
    return "attack." + tactic.strip().lower().replace(" ","-")

def _technique_tag(technique_id: str) -> str:
    return "attack." + technique_id.strip().lower()

def _logsource(rule: DetectionRule) -> dict:
    if rule.id in SIGNIN_RULES:
        return {"product": "azure", "service": "signinlogs"}
    return {"product": "m365", "service": "threat_management"}

def _detection(rule: DetectionRule) -> dict:
    logic = rule.logic

    if rule.id in SIGNIN_RULES:
        selection: dict = {"EventType": "signin"}
        if rule.id == "DET-003":
            selection["Status"] = "success"
        elif rule.id == "DET-004":
            selection["MfaResult"] = "denied"
        else:
            selection["Status"] = "failure"
        return {"selection":selection, "condition": "selection"}

    if rule.id == "DET-005":
        return {
            "selection": {
                "Operation": logic.get("operation", "ConsentToApplication"),
                "Permissions|contains": list(logic.get("suspicious_permissions", []))
            },
            "condition": "selection"
        }

    # DET-006 mailbox forwarding
    return {
        "selection": {
            "Operation": logic.get("operation", "New-InboxRule"),
            "Parameters|contains": list(logic.get("suspicious_fields", []))
        },
        "condition": "selection"
    }


def _threshold_note(rule: DetectionRule) -> str:
    logic = rule.logic
    if rule.id == "DET-001":
        return (
            f" Correlation: >= {logic['min_failed_attempts']} failures across "
            f">= {logic['min_unique_users']} users within {logic['window_minutes']} minutes."
        )
    if rule.id == "DET-002":
        return (
            f" Correlation: >= {logic['min_failed_attempts']} failures against one user "
            f"within {logic['window_minutes']} minutes."
        )
    if rule.id == "DET-003":
        return f" Correlation: successful logins from different countries within {logic['max_hours_between_logins']} hours."
    if rule.id == "DET-004":
        return (
            f" Correlation: >= {logic['min_mfa_denials']} MFA denials followed by success "
            f"within {logic['window_minutes']} minutes."
        )
    return ""


def rule_to_sigma(rule: DetectionRule) -> dict:
    """
        Return a single rule as a Sigma shaped dict
    """

    sigma = {
        "title": rule.name,
        "id": str(uuid.uuid5(SIGMA_NAMESPACE, rule.id)),
        "status": "experimental",
        "description": rule.description + _threshold_note(rule),
        "author": "attack-detection-and-response",
        "date": date.today().strftime("%Y/%m/%d"),
        "tags": [
            _tactic_tag(rule.mitre.tactic),
            _technique_tag(rule.mitre.technique_id)
        ],
        "logsource": _logsource(rule),
        "detection": _detection(rule),
        "falsepositives": rule.false_positives or ["Unknown"],
        "level": SEVERITY_TO_LEVEL[rule.severity]
    }
    return sigma


def export_all(out_dir: str | Path) -> list[Path]:
    """
        Write every rule to <out_dir>/<rule id lowercased>.yml in Sigma format
    """

    out_path = Path(out_dir)
    out_path.mkdir(parents= True, exist_ok= True)

    written: list[Path] = []
    for rule in load_rules().values():
        sigma = rule_to_sigma(rule)
        target = out_path / f"{rule.id.lower()}.yml"
        target.write_text(
            yaml.safe_dump(sigma, sort_keys= False, default_flow_style= False),
            encoding="utf-8"
        )
        written.append(target)

    return sorted(written)