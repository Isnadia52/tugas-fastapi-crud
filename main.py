from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from pydantic import BaseModel
from typing import List

# ==========================================
# 1. SETUP DATABASE (SQLAlchemy & SQLite)
# ==========================================
SQLALCHEMY_DATABASE_URL = "sqlite:///./items.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ==========================================
# 2. MODEL DATABASE (SQLAlchemy)
# ==========================================
class ItemDB(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String, index=True, nullable=True)

# Membuat tabel di database
Base.metadata.create_all(bind=engine)

# ==========================================
# 3. SCHEMA VALIDASI (Pydantic)
# ==========================================
class ItemBase(BaseModel):
    name: str
    description: str | None = None

class ItemCreate(ItemBase):
    pass

# Ini adalah skema validasi Pydantic untuk Output (Sesuai syarat tugas)
class ItemResponse(ItemBase):
    id: int

    class Config:
        from_attributes = True # Agar Pydantic bisa membaca data dari SQLAlchemy

# ==========================================
# 4. INSTANSIASI APLIKASI FASTAPI
# ==========================================
app = FastAPI(title="Tugas Individu FastAPI", description="API untuk CRUD Dasar Items")

# Dependency untuk mendapatkan sesi database
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ==========================================
# 5. ENDPOINTS (Sesuai Tugas)
# ==========================================

# (Opsional) Endpoint POST untuk menambahkan data agar GET tidak kosong saat dites
@app.post("/items/", response_model=ItemResponse, tags=["Items"])
def create_item(item: ItemCreate, db: Session = Depends(get_db)):
    db_item = ItemDB(name=item.name, description=item.description)
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

# TUGAS UTAMA: GET /items/
@app.get("/items/", response_model=List[ItemResponse], tags=["Items"])
def read_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    items = db.query(ItemDB).offset(skip).limit(limit).all()
    return items

# TUGAS UTAMA: GET /items/{id}
@app.get("/items/{item_id}", response_model=ItemResponse, tags=["Items"])
def read_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(ItemDB).filter(ItemDB.id == item_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Item tidak ditemukan")
    return item