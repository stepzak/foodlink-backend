import uuid
from typing import Annotated

from fastapi import HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import or_, select
from sqlalchemy.sql.functions import count

import models
from schemas import ExceptionModel, ExceptionDetails, TokenModel
from services.users_service.schemas.auth import UserRegisterDTO, UserGetDTO
from utils.auth_utils import AuthUsersUtils
from fastapi.routing import APIRouter

from utils.basic_utils import db_dep

user_dep = Annotated[models.User, Depends(AuthUsersUtils.get_by_token)]
router = APIRouter(prefix = "/auth")


@router.post("/register", status_code=201)
async def register(user: UserRegisterDTO, db: db_dep):
    user_dict = user.model_dump()
    stmt1 = select(count(models.User.id)).where(
        models.User.mail == user.mail)

    stmt2 = select(count(models.User.id)).where(
        models.User.phone_number == user.phone_number)
    res1 = await db.execute(stmt1)
    res2 = await db.execute(stmt2)
    mail_exists = res1.first()[0]
    phone_exists = res2.first()[0]

    if mail_exists+phone_exists != 0:
        loc = ["email", "phone"]
        return ExceptionModel(status_code=400,
                              details = ExceptionDetails(
                                  problem="unique_failed",
                                  location=loc[mail_exists != 0])
                              )

    user_dict["password"] = AuthUsersUtils.encrypt_pass(user_dict["password"])
    user_dict["public_id"] = str(uuid.uuid4())


    new_user = models.User(**user_dict)
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return UserGetDTO.model_validate(new_user, from_attributes=True)


@router.post("/login", response_model=TokenModel)
async def login(login_form: Annotated[OAuth2PasswordRequestForm, Depends()], db: db_dep):
    username = login_form.username
    stmt = select(models.User).filter(
        or_(
            models.User.phone_number==username,
            models.User.mail==username
            )
                                       )
    res = await db.execute(stmt)
    first = res.first()
    if not first:
        raise HTTPException(status_code = 403, detail="Неверный логин или пароль")

    user = first[0]

    if not AuthUsersUtils.verify(login_form.password, user.password):
        raise HTTPException(status_code = 403, detail="Неверный логин или пароль")

    payload = {
        "public_id": user.public_id
    }

    return AuthUsersUtils.create_token(payload)

@router.get("/profile", response_model=UserGetDTO)
async def get_user(user: user_dep):
    """Get user info by token"""


    return UserGetDTO.model_validate(user, from_attributes=True)