from fastapi import FastAPI
import uvicorn
from aviation.views import router as aviation_router
from views.airport import router as airport_router
from views.ticket import router as ticket_router
from views.race import router as race_router
from views.user import router as user_router


app = FastAPI()
app.include_router(aviation_router)
app.include_router(airport_router)
app.include_router(ticket_router)
app.include_router(race_router)
app.include_router(user_router)

if __name__ == "__main__":
    uvicorn.run("main:app", port=8080, reload=True)