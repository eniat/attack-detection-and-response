import sys

from pathlib import Path

# Make the backend app package importable regardless of where this is run from
BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.services.rule_loader import RuleLoadError,load_rules

def main() -> int:
    load_rules.cache_clear()
    try:
        rules = load_rules()
    except RuleLoadError as exc:
        print(f"[FAIL] {exc}")
        return 1

    for rule_id in sorted(rules):
        rule = rules[rule_id]
        print(f"[OK]  {rule.id}  {rule.severity:<8}  {rule.mitre.technique_id:<10}  {rule.name}")

    print(f"\nValidated {len(rules)} detection rules.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())