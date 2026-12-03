from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class APIModel(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class AddressInput(APIModel):
    zipcode: str | None = Field(default=None, min_length=8, max_length=8)
    houseNumber: str | None = Field(default=None, max_length=10)
    complement: str | None = Field(default=None, max_length=100)

    @field_validator("zipcode")
    @classmethod
    def validate_zipcode(cls, value: str | None) -> str | None:
        if value is not None and (
            not value.isascii() or not value.isdigit()
        ):
            raise ValueError("O CEP deve conter apenas dígitos.")
        return value


class ClientInput(APIModel):
    name: str = Field(min_length=1, max_length=100)
    cpf: str = Field(min_length=11, max_length=11)
    email: EmailStr = Field(max_length=150)
    addresses: list[AddressInput] = Field(default_factory=list)

    @field_validator("cpf")
    @classmethod
    def validate_cpf(cls, value: str) -> str:
        if not value.isascii() or not value.isdigit():
            raise ValueError("O CPF deve conter apenas dígitos.")
        return value


class DebtInput(APIModel):
    amount: Decimal = Field(gt=0, allow_inf_nan=False)
    description: str = Field(min_length=1, max_length=255)
    status: Literal["PENDING", "PAID"]
    lawsuitNumber: str | None = Field(default=None, max_length=25)


class DebtPatch(APIModel):
    amount: Decimal | None = Field(default=None, gt=0, allow_inf_nan=False)
    description: str | None = Field(default=None, min_length=1, max_length=255)
    status: Literal["PENDING", "PAID"] | None = None
    lawsuitNumber: str | None = Field(default=None, max_length=25)


class AddressResponse(APIModel):
    zipcode: str | None
    houseNumber: str | None
    complement: str | None


class DebtResponse(APIModel):
    id: str
    clientId: str
    amount: str
    description: str
    status: str
    lawsuitNumber: str | None
    receiptUrl: str | None


class ClientResponse(APIModel):
    id: str
    name: str
    cpf: str
    email: str
    addresses: list[AddressResponse]
    debts: list[DebtResponse]
