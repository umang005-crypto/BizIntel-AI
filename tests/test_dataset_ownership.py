"""Owner-isolation tests that do not require PostgreSQL or Gemini."""
import io

import pandas as pd
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, select, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from api.dependencies import get_current_user, get_db
from api.main import app
from database.user_models import Base, Dataset, QueryHistory, User


def _isolated_app():
    engine = create_engine("sqlite+pysqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(engine)
    with Session() as db:
        user = User(email="owner@example.com", full_name="Dataset Owner", hashed_password="unused")
        db.add(user); db.commit(); current_id = user.id

    def override_db():
        with Session() as db:
            yield db

    def override_user():
        with Session() as db:
            yield db.get(User, current_id)

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_user] = override_user
    return engine, Session, TestClient(app)


def test_history_owner_isolation_and_disabled_datasets():
    engine = create_engine("sqlite+pysqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(engine)
    with Session() as db:
        user_a = User(email="a@example.com", full_name="Analyst A", hashed_password="unused")
        user_b = User(email="b@example.com", full_name="Analyst B", hashed_password="unused")
        db.add_all([user_a, user_b]); db.flush()
        dataset_a = Dataset(user_id=user_a.id, dataset_name="A Sales", original_filename="a.csv",
                            table_name=f"dataset_{user_a.id}_abcdef1234", columns_json=[{"name": "sales", "type": "int64"}], row_count=1)
        dataset_b = Dataset(user_id=user_b.id, dataset_name="B Sales", original_filename="b.csv",
                            table_name=f"dataset_{user_b.id}_abcdef5678", columns_json=[{"name": "sales", "type": "int64"}], row_count=1)
        db.add_all([dataset_a, dataset_b]); db.flush()
        db.add_all([
            QueryHistory(user_id=user_a.id, dataset_id=dataset_a.id, question="A question", generated_sql="SELECT 1", insight="A"),
            QueryHistory(user_id=user_b.id, dataset_id=dataset_b.id, question="B question", generated_sql="SELECT 1", insight="B"),
        ])
        db.commit()
        a_id, b_id, current_id = dataset_a.id, dataset_b.id, user_a.id

    def override_db():
        with Session() as db:
            yield db

    def override_user():
        with Session() as db:
            yield db.get(User, current_id)

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_user] = override_user
    client = TestClient(app)
    try:
        assert client.get("/datasets").status_code == 503
        assert client.get(f"/datasets/{b_id}").status_code == 503
        assert client.delete(f"/datasets/{b_id}").status_code == 503

        history = client.get("/history").json()["history"]
        assert [item["question"] for item in history] == ["A question"]
        assert client.get(f"/history/{b_id}").status_code == 404
    finally:
        client.close()
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()

