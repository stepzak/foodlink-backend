import datetime
import os
from typing import Dict, Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from passlib.context import CryptContext
from sqlalchemy import select

import models
from utils.basic_utils import db_dep

cryptoctx = CryptContext(schemes="bcrypt")

ACCESS_EXP = float(os.environ.get("ACCESS_EXPIRE"))
REFRESH_EXP = float(os.environ.get("REFRESH_EXPIRE"))
KEY = os.environ.get("KEY")

class AuthUtils:

    @staticmethod
    def encrypt_pass(plain_pass):
        return cryptoctx.encrypt(plain_pass)

    @staticmethod
    def verify(plain_pass, hash_pass):
        return cryptoctx.verify(plain_pass, hash_pass)

    @staticmethod
    def create_token(payload: Dict):
        payload_refresh = payload.copy()
        payload_access = payload.copy()
        payload_access["type"] = "access"
        payload_access["exp"] = datetime.datetime.now() + datetime.timedelta(minutes=ACCESS_EXP)

        payload_refresh["type"] = "refresh"
        payload_refresh["exp"] = datetime.datetime.now() + datetime.timedelta(minutes=REFRESH_EXP)

        access = jwt.encode(payload_access, key=KEY, algorithm="HS256")
        refresh = jwt.encode(payload_refresh, key=KEY, algorithm="HS256")
        return {
            "access_token": access,
            "refresh_token": refresh
        }


class AuthUsersUtils(AuthUtils):
    class UserOAuth2PasswordBearer(OAuth2PasswordBearer):
        pass

    oauth2_scheme_user = UserOAuth2PasswordBearer(tokenUrl="/user/auth/login")

    @staticmethod
    def create_token(payload: Dict):
        payload["user_type"] = "user"
        return super(AuthUsersUtils, AuthUsersUtils).create_token(payload)

    @staticmethod
    async def get_by_token(token: Annotated[oauth2_scheme_user, Depends()], db: db_dep):
        try:

            payload = jwt.decode(token, key=KEY, algorithms=["HS256"])
            public_id = payload["public_id"]
            if payload["user_type"] == "user":
                stmt = select(models.User).filter_by(public_id=public_id)
                user = await db.execute(stmt)

                us = user.first()[0]
                return us
        except JWTError:
            return {"exception": True, "code": 401, "message": "Неверный токен"}

class AuthOrganizationUtils(AuthUtils):
    class OrganizationOAuth2PasswordBearer(OAuth2PasswordBearer):
        pass

    oauth2_scheme_organization = OrganizationOAuth2PasswordBearer(tokenUrl="/organization/auth/login")

    @staticmethod
    async def get_by_token(token: Annotated[oauth2_scheme_organization, Depends()], db: db_dep):
        try:

            payload = jwt.decode(token, key=KEY, algorithms=["HS256"])
            public_id = payload["public_id"]
            if payload["user_type"] == "organization":
                stmt = select(models.Organization).filter_by(public_id=public_id)
                user = await db.execute(stmt)

                us = user.first()[0]
                return us
        except JWTError:
            return {"exception": True, "code": 401, "message": "Неверный токен"}

    user_dep = Annotated[models.Organization, Depends(get_by_token)]

