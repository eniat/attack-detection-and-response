from app.services.rule_loader import load_rules
from app.services import detection_engine

def test_pack_loads_all_six_rules():
    rules = load_rules()
    assert set(rules) == {"DET-001", "DET-002", "DET-003", "DET-004", "DET-005", "DET-006"}

def test_engine_thresholds_come_from_pack():
    # Values must match proving load_rules() is actually being used to configure the detection engine
    assert detection_engine.PASSWORD_SPRAY_MIN_FAILURES == load_rules()["DET-001"].logic["min_failed_attempts"]
    assert detection_engine.BRUTE_FORCE_MIN_FAILURES == load_rules()["DET-002"].logic["min_failed_attempts"]
    assert detection_engine.MFA_FATIGUE_MIN_DENIALS == load_rules()["DET-004"].logic["min_mfa_denials"]

def test_rules_expose_valid_mitre_mapping():
    for rule in load_rules().values():
        assert rule.mitre.technique_id.startswith("T")
        assert rule.severity in {"Low", "Medium", "High", "Critical"}