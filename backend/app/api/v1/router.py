"""Main API v1 router."""

from fastapi import APIRouter

from app.api.v1 import auth, users, projects, videos, scripts, assets, generation, compositions, exports

api_router = APIRouter()

# Include all route modules
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(projects.router, prefix="/projects", tags=["Projects"])
api_router.include_router(videos.router, prefix="/videos", tags=["Videos"])
api_router.include_router(scripts.router, prefix="/scripts", tags=["Scripts"])
api_router.include_router(assets.router, prefix="/assets", tags=["Assets"])
api_router.include_router(generation.router, prefix="/generation", tags=["Generation"])
api_router.include_router(compositions.router, prefix="/compositions", tags=["Compositions"])
api_router.include_router(exports.router, prefix="/exports", tags=["Exports"])
