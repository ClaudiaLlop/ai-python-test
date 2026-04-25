from fastapi import FastAPI
from routes import router

app = FastAPI(title="Notification Service (Technical Test)")
app.include_router(router)
