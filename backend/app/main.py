from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import tracker
from .database import Base, engine
from .api import upload
from .api import diet
from .api import shopping
from .api import auth
from .api import profile_api

from .models.user import User
from .models.profile_db import Profile, Analysis, MealPlan, SavedRecipe, ShoppingListRecord

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Destekli Akıllı Tarif Asistanı ve Diyet Planlama Platformu",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router)
app.include_router(diet.router)
app.include_router(shopping.router)
app.include_router(profile_api.router)
app.include_router(tracker.router)
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])


@app.get("/")
def root():
    return {"message": "AI Diet Assistant Backend çalışıyor"}