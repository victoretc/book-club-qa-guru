from app.db import SessionLocal
from app.repository import seed


def main() -> None:
    with SessionLocal() as session:
        seed(session)


if __name__ == "__main__":
    main()
