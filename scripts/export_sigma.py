import sys

from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.services.sigma_export import export_all

def main() -> int:
    out_dir = REPO_ROOT / "sigma"
    written = export_all(out_dir)
    for path in written:
        print(f"[WROTE] {path.relative_to(REPO_ROOT)}")
    print(f"\nPublished {len(written)} Sigma rules to {out_dir.relative_to(REPO_ROOT)}/")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())