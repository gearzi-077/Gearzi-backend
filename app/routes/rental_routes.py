from fastapi import (
    APIRouter,
    Depends,
    status
)

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.dependencies.auth_dependencies import (
    get_current_user
)

from app.dependencies.admin_dependencies import (
    require_admin_role
)

from app.schemas.rental_schema import (
    RentalRequestCreate,
    RentalRequestResponse,
    RentalRequestUpdateStatus,
    RentalDetailsResponse
)

from app.services.rental_service import (
    RentalService
)

router = APIRouter(
    prefix="/rentals",
    tags=["Rentals"]
)


@router.post(
    "/",
    response_model=RentalRequestResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_rental_request(
    data: RentalRequestCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return await RentalService.create_request(
        db,
        current_user["id"],
        data
    )


@router.get(
    "/",
    response_model=list[RentalRequestResponse],
    dependencies=[Depends(require_admin_role)]
)
async def get_all_rentals(
    db: Session = Depends(get_db)
):
    return await RentalService.get_all_requests(
        db
    )


@router.get(
    "/status/{status_value}",
    response_model=list[RentalRequestResponse],
    dependencies=[Depends(require_admin_role)]
)
async def get_rentals_by_status(
    status_value: str,
    db: Session = Depends(get_db)
):
    return await RentalService.get_requests_by_status(
        db,
        status_value
    )


@router.get(
    "/{rental_id}/details",
    response_model=RentalDetailsResponse,
    dependencies=[Depends(require_admin_role)]
)
async def get_rental_details(
    rental_id: int,
    db: Session = Depends(get_db)
):
    return await RentalService.get_rental_details(
        db,
        rental_id
    )


# ✅ Added: Get all rentals for the currently logged-in user
@router.get(
    "/my",
    response_model=list[RentalRequestResponse]
)
async def get_my_rentals(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return await RentalService.get_my_rentals(
        db,
        current_user["id"]
    )


# ✅ Added: Get a specific rental for the currently logged-in user
@router.get(
    "/my/{rental_id}",
    response_model=RentalRequestResponse
)
async def get_my_rental(
    rental_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return await RentalService.get_my_rental(
        db,
        current_user["id"],
        rental_id
    )


@router.get(
    "/{rental_id}",
    response_model=RentalRequestResponse,
    dependencies=[Depends(require_admin_role)]
)
async def get_rental(
    rental_id: int,
    db: Session = Depends(get_db)
):
    return await RentalService.get_request(
        db,
        rental_id
    )


@router.put(
    "/{rental_id}/status",
    response_model=RentalRequestResponse,
    dependencies=[Depends(require_admin_role)]
)
async def update_rental_status(
    rental_id: int,
    data: RentalRequestUpdateStatus,
    db: Session = Depends(get_db)
):
    return await RentalService.update_status(
        db,
        rental_id,
        data
    )