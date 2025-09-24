import uvicorn
from fastapi import FastAPI

from services.users_service.routes.root import users_root

app = FastAPI(docs_url="/docs")
app.include_router(users_root)

if __name__ == "__main__":
    uvicorn.run(app, port = 5000)