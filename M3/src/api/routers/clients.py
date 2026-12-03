from fastapi import APIRouter, HTTPException

from src.api.dependencies import DatabaseDependency
from src.api.schemas import ClientInput, ClientResponse, DebtInput, DebtResponse
from src.api.serializers import (
    client_response,
    client_responses,
    debt_response,
    status_to_storage,
)

router = APIRouter(prefix="/clients", tags=["clients"])

@router.post("", response_model=ClientResponse, status_code=201)
def create_client(
    payload: ClientInput,
    db: DatabaseDependency,
) -> ClientResponse:
    
    existing_clients = db.get_clientes()
    
    if any(client["cpf"] == payload.cpf for client in existing_clients):
        raise HTTPException(status_code=409, detail="CPF já cadastrado.")
    if any(
        client["email"].casefold() == str(payload.email).casefold()
        for client in existing_clients
    ):
        raise HTTPException(status_code=409, detail="E-mail já cadastrado.")

    client_id = db.create_cliente(
        {
            "nome": payload.name,
            "cpf": payload.cpf,
            "email": str(payload.email),
            "enderecos_ids": [],
        }
    )
    
    address_ids = [
        db.create_endereco(
            {
                "cep": address.zipcode,
                "numero": address.houseNumber,
                "complemento": address.complement,
                "cliente_id": client_id,
            }
        )
        for address in payload.addresses
    ]
    if address_ids:
        db.update_cliente(client_id, {"enderecos_ids": address_ids})

    client = db.get_cliente(client_id)
    if client is None:
        raise RuntimeError("O cliente foi salvo, mas não pôde ser recuperado.")
    return client_response(db, client)


@router.get("", response_model=list[ClientResponse])
def list_clients(db: DatabaseDependency) -> list[ClientResponse]:
    return client_responses(db, db.get_clientes())


@router.get("/{client_id}", response_model=ClientResponse)
def get_client(client_id: str, db: DatabaseDependency) -> ClientResponse:
    client = db.get_cliente(client_id)
    if client is None:
        raise HTTPException(status_code=404, detail="Cliente não encontrado.")
    return client_response(db, client)


@router.post(
    "/{client_id}/debts",
    response_model=DebtResponse,
    status_code=201,
)
def create_debt(
    client_id: str,
    payload: DebtInput,
    db: DatabaseDependency
) -> DebtResponse:
    
    if db.get_cliente(client_id) is None:
        raise HTTPException(status_code=404, detail="Cliente não encontrado.")

    debt_id = db.create_divida(
        {
            "valor": payload.amount,
            "objeto": payload.description,
            "situacao": status_to_storage(payload.status),
            "numero_processo": payload.lawsuitNumber,
            "comprovante": None,
        },
        client_id,
    )
    debt = db.get_divida(debt_id)
    
    if debt is None:
        raise RuntimeError("A dívida foi salva, mas não pôde ser recuperada.")
    
    return debt_response(debt)


@router.get("/{client_id}/debts", response_model=list[DebtResponse])
def list_client_debts(
    client_id: str,
    db: DatabaseDependency,
) -> list[DebtResponse]:
    
    if db.get_cliente(client_id) is None:
        raise HTTPException(status_code=404, detail="Cliente não encontrado.")
    
    return [
        debt_response(debt)
        for debt in db.get_dividas()
        if debt["cliente_id"] == client_id
    ]
