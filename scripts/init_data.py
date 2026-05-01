from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.db.session import SessionLocal, engine
from app.models import Base
from app.services.collector_service import seed_mock_data
from app.services.report_service import generate_monthly_report


def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed = seed_mock_data(db, months=6, reset=True)
        report = generate_monthly_report(db)
        print({'seed': seed, 'report': f'{report.year}-{report.month:02d}'})
    finally:
        db.close()


if __name__ == '__main__':
    main()