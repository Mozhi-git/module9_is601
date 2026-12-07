from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.models import Calculation, User
from app.schemas import CalculationRead, CalculationRequest
from app.security import get_current_user
from app.operations.factory import CalculationFactory


router = APIRouter(
    prefix="/calculations",
    tags=["Calculations"],
)


@router.get("", response_model=list[CalculationRead])
def browse_calculations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    calculations = db.scalars(
        select(Calculation)
        .where(Calculation.user_id == current_user.id)
        .order_by(Calculation.id)
    ).all()

    return calculations


@router.get("/{calculation_id}", response_model=CalculationRead)
def read_calculation(
    calculation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    calculation = db.scalar(
        select(Calculation).where(
            Calculation.id == calculation_id,
            Calculation.user_id == current_user.id,
        )
    )

    if calculation is None:
        raise HTTPException(
            status_code=404,
            detail="Calculation not found",
        )

    return calculation


@router.post("", response_model=CalculationRead, status_code=201)
def add_calculation(
    data: CalculationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    operation = CalculationFactory.create(data.type)
    result = operation(data.a, data.b)

    calculation = Calculation(
        a=data.a,
        b=data.b,
        type=data.type,
        result=result,
        user_id=current_user.id,
    )

    db.add(calculation)
    db.commit()
    db.refresh(calculation)

    return calculation


@router.put("/{calculation_id}", response_model=CalculationRead)
def edit_calculation(
    calculation_id: int,
    data: CalculationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    calculation = db.scalar(
        select(Calculation).where(
            Calculation.id == calculation_id,
            Calculation.user_id == current_user.id,
        )
    )

    if calculation is None:
        raise HTTPException(
            status_code=404,
            detail="Calculation not found",
        )

    operation = CalculationFactory.create(data.type)
    result = operation(data.a, data.b)

    calculation.a = data.a
    calculation.b = data.b
    calculation.type = data.type
    calculation.result = result

    db.commit()
    db.refresh(calculation)

    return calculation


@router.delete("/{calculation_id}", status_code=204)
def delete_calculation(
    calculation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    calculation = db.scalar(
        select(Calculation).where(
            Calculation.id == calculation_id,
            Calculation.user_id == current_user.id,
        )
    )

    if calculation is None:
        raise HTTPException(
            status_code=404,
            detail="Calculation not found",
        )

    db.delete(calculation)
    db.commit()

    return None
