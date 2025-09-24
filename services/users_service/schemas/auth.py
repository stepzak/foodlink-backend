from pydantic import BaseModel, Field, EmailStr

class UserBaseDTO(BaseModel):
    full_name: str
    phone_number: str
    mail: EmailStr

class UserRegisterDTO(UserBaseDTO):
    password: str

class UserGetDTO(UserBaseDTO):
    public_id: str
    balance: float
    admin: bool