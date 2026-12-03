from src.api.schemas import AddressResponse, ClientResponse, DebtResponse
from src.data import JsonData


def status_to_storage(status: str) -> str:
    return {"PENDING": "Pendente", "PAID": "Pago"}.get(status, status)


def status_to_api(status: str) -> str:
    return {"Pendente": "PENDING", "Pago": "PAID"}.get(status, status)


def debt_response(debt: dict) -> DebtResponse:
    return DebtResponse(
        id=debt["id"],
        clientId=debt["cliente_id"],
        amount=str(debt["valor"]),
        description=debt["objeto"],
        status=status_to_api(debt["situacao"]),
        lawsuitNumber=debt.get("numero_processo"),
        receiptUrl=(
            f"/debts/{debt['id']}/receipt"
            if debt.get("comprovante")
            else None
        ),
    )


def client_responses(db: JsonData, clients: list[dict]) -> list[ClientResponse]:
    if not clients:
        return []

    addresses_by_id = {}
    addresses_by_client = {}
    for address in db.get_enderecos():
        addresses_by_id[address["id"]] = address
        client_id = address.get("cliente_id")
        if client_id is not None:
            addresses_by_client.setdefault(client_id, []).append(address)

    debts_by_client = {}
    for debt in db.get_dividas():
        debts_by_client.setdefault(debt["cliente_id"], []).append(debt)

    responses = []
    for client in clients:
        address_ids = client.get("enderecos_ids", [])
        if address_ids:
            addresses = [
                addresses_by_id[address_id]
                for address_id in address_ids
                if address_id in addresses_by_id
            ]
        else:
            addresses = addresses_by_client.get(client["id"], [])

        responses.append(
            ClientResponse(
                id=client["id"],
                name=client["nome"],
                cpf=client["cpf"],
                email=client["email"],
                addresses=[
                    AddressResponse(
                        zipcode=address["cep"],
                        houseNumber=address["numero"],
                        complement=address["complemento"],
                    )
                    for address in addresses
                ],
                debts=[
                    debt_response(debt)
                    for debt in debts_by_client.get(client["id"], [])
                ],
            )
        )
    return responses


def client_response(db: JsonData, client: dict) -> ClientResponse:
    return client_responses(db, [client])[0]
