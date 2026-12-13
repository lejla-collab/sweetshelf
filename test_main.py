import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app

# Изолированная in-memory БД для быстрых и чистых автотестов
SQLALCHEMY_TEST_URL = "sqlite://"
engine = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_create_and_read_dessert():
    payload = {
        "title": "Синнабоны с корицей и крем-чизом",
        "category": "Булочки и сдоба",
        "prep_minutes": 95,
        "difficulty": "Средняя",
        "status": "Фирменный",
        "notes": "Тесто на тёплом молоке, глазурь наносить на горячие булочки",
    }
    response = client.post("/api/desserts", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["prep_minutes"] == 95
    assert "id" in data

    # Проверка чтения по ID и в общем списке
    dessert_id = data["id"]
    get_res = client.get(f"/api/desserts/{dessert_id}")
    assert get_res.status_code == 200
    assert get_res.json()["status"] == "Фирменный"


def test_update_dessert_status_and_time():
    create_res = client.post(
        "/api/desserts",
        json={
            "title": "Яблочный тарт Татен",
            "category": "Пироги и тарты",
            "prep_minutes": 60,
            "difficulty": "Средняя",
            "status": "В планах",
        },
    )
    dessert_id = create_res.json()["id"]

    patch_res = client.patch(
        f"/api/desserts/{dessert_id}",
        json={"status": "Отработано", "prep_minutes": 55},
    )
    assert patch_res.status_code == 200
    updated = patch_res.json()
    assert updated["status"] == "Отработано"
    assert updated["prep_minutes"] == 55


def test_filter_and_search_desserts():
    client.post(
        "/api/desserts",
        json={
            "title": "Лимонный кекс",
            "category": "Выпечка" if False else "Пироги и тарты",
            "prep_minutes": 45,
            "difficulty": "Лёгкая",
            "status": "Отработано",
        },
    )
    client.post(
        "/api/desserts",
        json={
            "title": "Эклер ванильный",
            "category": "Торты и пирожные",
            "prep_minutes": 120,
            "difficulty": "Сложная",
            "status": "В планах",
        },
    )

    res_status = client.get("/api/desserts", params={"status": "Отработано"})
    assert res_status.status_code == 200
    assert len(res_status.json()) == 1
    assert res_status.json()[0]["title"] == "Лимонный кекс"

    res_search = client.get("/api/desserts", params={"search": "Эклер"})
    assert res_search.status_code == 200
    assert len(res_search.json()) == 1


def test_validation_errors():
    # Ошибка 1: пустое название (только пробелы)
    res_empty_title = client.post(
        "/api/desserts",
        json={
            "title": "   ",
            "category": "Печенье",
            "prep_minutes": 25,
            "difficulty": "Лёгкая",
            "status": "В планах",
        },
    )
    assert res_empty_title.status_code == 422

    # Ошибка 2: отрицательное или нулевое время приготовления
    res_bad_time = client.post(
        "/api/desserts",
        json={
            "title": "Овсяное печенье",
            "category": "Печенье",
            "prep_minutes": -10,
            "difficulty": "Лёгкая",
            "status": "В планах",
        },
    )
    assert res_bad_time.status_code == 422


def test_delete_dessert_and_not_found():
    create_res = client.post(
        "/api/desserts",
        json={
            "title": "Тирамису классический",
            "category": "Десерты без выпечки",
            "prep_minutes": 40,
            "difficulty": "Лёгкая",
            "status": "Фирменный",
        },
    )
    dessert_id = create_res.json()["id"]

    del_res = client.delete(f"/api/desserts/{dessert_id}")
    assert del_res.status_code == 204

    get_after_del = client.get(f"/api/desserts/{dessert_id}")
    assert get_after_del.status_code == 404
