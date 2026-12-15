import os

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.routers import testing
from app.routers import crm 
from app.routers import booking
from app.routers import establishment
from app.routers import admin
from app.routers import tug_new
from app.routers import partners
from app.routers import partner_admin
from app.routers import landing_v2
from app.routers import pf

app = FastAPI(title="GoRhino")

@app.get("/")
async def root():
    return RedirectResponse(url="/benefits")


# The redesign was previewed at /benefits_new before it replaced /benefits
@app.get("/benefits_new{rest:path}")
async def benefits_new_moved(rest: str):
    return RedirectResponse(url=f"/benefits{rest}", status_code=301)

#ROUTERS
app.include_router(testing.router)
app.include_router(crm.router)
app.include_router(booking.router)
app.include_router(establishment.router)
app.include_router(admin.router)
app.include_router(tug_new.router)
app.include_router(partners.router)
app.include_router(partner_admin.router)
app.include_router(landing_v2.router)
app.include_router(pf.router)

# app/static is gitignored (partner images live in blob storage), so a fresh
# checkout may not have it; StaticFiles refuses to start without the folder.
os.makedirs("app/static", exist_ok=True)

app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static",
)