from contextlib import asynccontextmanager
from pathlib import Path
from typing import List, Optional
from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from database import SessionLocal, get_db
from models import Dessert
from schemas import DessertCreate, DessertOut, DessertUpdate

INITIAL_DESSERTS = [
    {
        "title": "Синнабоны с корицей и крем-чизом",
        "category": "Булочки и сдоба",
        "prep_minutes": 95,
        "difficulty": "Средняя",
        "status": "Фирменный",
        "notes": "Мягкое сдобное тесто на тёплом молоке, начинка из тростникового сахара с корицей и глазурь на основе сливочного сыра.",
    },
    {
        "title": "Яблочный тарт Татен с карамелью",
        "category": "Пироги и тарты",
        "prep_minutes": 65,
        "difficulty": "Средняя",
        "status": "Отработано",
        "notes": "Карамелизированные яблоки в сливочном масле под хрустящим слоёным тестом. Подавать тёплым с шариком пломбира.",
    },
    {
        "title": "Классический тирамису с маскарпоне",
        "category": "Десерты без выпечки",
        "prep_minutes": 40,
        "difficulty": "Лёгкая",
        "status": "Фирменный",
        "notes": "Савоярди, пропитанные крепким эспрессо, нежный крем на желтках и маскарпоне, сверху несладкий какао-порошок.",
    },
    {
        "title": "Шоколадное печенье с морской солью",
        "category": "Печенье",
        "prep_minutes": 30,
        "difficulty": "Лёгкая",
        "status": "Отработано",
        "notes": "Хрустящие края и тягучая серединка с кусочками тёмного шоколада 70%. Выпекать ровно 11 минут при 180 °C.",
    },
    {
        "title": "Фисташковый рулет с малиной",
        "category": "Торты и пирожные",
        "prep_minutes": 80,
        "difficulty": "Сложная",
        "status": "В планах",
        "notes": "Воздушный меренговый корж с дроблёной фисташкой, крем-чиз на сливках и свежая малина.",
    },
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    db = SessionLocal()
    try:
        count = db.execute(select(func.count(Dessert.id))).scalar()
        if count == 0:
            for item in INITIAL_DESSERTS:
                db.add(Dessert(**item))
            db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()
    yield


app = FastAPI(
    title="SweetShelf API",
    description="Каталог авторской выпечки и десертов",
    version="1.0.0",
    lifespan=lifespan,
)

STATIC_DIR = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def serve_index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health_check():
    return {"status": "ok", "app": "SweetShelf"}


@app.get("/api/desserts", response_model=List[DessertOut])
def list_desserts(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    search: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    stmt = select(Dessert).order_by(Dessert.id.desc())
    if status_filter and status_filter != "Все":
        stmt = stmt.where(Dessert.status == status_filter)
    if search and search.strip():
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(Dessert.title.ilike(pattern))
    return db.execute(stmt).scalars().all()


@app.get("/api/desserts/{dessert_id}", response_model=DessertOut)
def get_dessert(dessert_id: int, db: Session = Depends(get_db)):
    dessert = db.get(Dessert, dessert_id)
    if not dessert:
        raise HTTPException(status_code=404, detail="Десерт не найден")
    return dessert


@app.post("/api/desserts", response_model=DessertOut, status_code=status.HTTP_201_CREATED)
def create_dessert(payload: DessertCreate, db: Session = Depends(get_db)):
    dessert = Dessert(**payload.model_dump())
    db.add(dessert)
    db.commit()
    db.refresh(dessert)
    return dessert


@app.patch("/api/desserts/{dessert_id}", response_model=DessertOut)
def update_dessert(dessert_id: int, payload: DessertUpdate, db: Session = Depends(get_db)):
    dessert = db.get(Dessert, dessert_id)
    if not dessert:
        raise HTTPException(status_code=404, detail="Десерт не найден")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(dessert, field, value)

    db.commit()
    db.refresh(dessert)
    return dessert


@app.delete("/api/desserts/{dessert_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_dessert(dessert_id: int, db: Session = Depends(get_db)):
    dessert = db.get(Dessert, dessert_id)
    if not dessert:
        raise HTTPException(status_code=404, detail="Десерт не найден")

    db.delete(dessert)
    db.commit()
    return None
