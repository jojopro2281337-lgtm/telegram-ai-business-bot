from .applications import router as applications_router
from .common import router as common_router
from .start import router as start_router


routers = (start_router, applications_router, common_router)
