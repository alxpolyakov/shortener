from fastapi import APIRouter


from .urls import router as urls_router

main_router = APIRouter()


main_router.include_router(urls_router, tags=["urls"])
