import sys

from app.config import RAW_DIR
from app.database import SessionLocal
from app.datasets import LOAD_ORDER, read_csv_bytes
from app.errors import DataValidationError
from app.loader import load_dataset
def main() -> int:
    with SessionLocal() as db:
        for name in LOAD_ORDER:
            path = RAW_DIR / f"{name}.csv"
            if not path.exists():
                print(f"[SKIP] {name}: {path} not found")
                continue
            try:
                df = read_csv_bytes(name, path.read_bytes())
                result = load_dataset(db, name, df)
            except DataValidationError as exc:
                print(f"[FAIL] {name}:")
                for line in exc.errors:
                    print("   -", line)
                return 1
            print(f"[OK]   {name}: {result['inserted']} inserted, {result['updated']} updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())