from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from src.api.routers.debts import MAX_RECEIPT_BYTES
from src.server import create_app


@pytest.fixture
def api_client(tmp_path):
    app = create_app(tmp_path / "database")
    with TestClient(app) as client:
        yield client


def create_client(api_client, **overrides):
    payload = {
        "name": "Vitor Costa",
        "cpf": "52998224725",
        "email": "vitor@example.com",
        "addresses": [
            {
                "zipcode": "88101000",
                "houseNumber": "123",
                "complement": "Apartamento 302",
            }
        ],
    }
    payload.update(overrides)
    return api_client.post("/clients", json=payload)


def create_debt(api_client, client_id, **overrides):
    payload = {
        "amount": 1500.50,
        "description": "Empréstimo pessoal",
        "status": "PENDING",
        "lawsuitNumber": "12345",
    }
    payload.update(overrides)
    return api_client.post(f"/clients/{client_id}/debts", json=payload)


def test_web_assets_are_served_by_the_api(api_client):
    page = api_client.get("/")
    script = api_client.get("/app.js")
    modules = [
        "/services/http.js",
        "/services/client-service.js",
        "/services/debt-service.js",
        "/storage/client-cache.js",
        "/ui/debts-table.js",
        "/ui/form-validation.js",
    ]

    assert page.status_code == 200
    assert "Gestão de Dívidas" in page.text
    assert '<script type="module" src="app.js"></script>' in page.text
    assert 'id="clearCacheButton"' in page.text
    assert script.status_code == 200
    assert 'from "./services/client-service.js"' in script.text
    module_responses = {
        path: api_client.get(path)
        for path in modules
    }
    for module in module_responses.values():
        assert module.status_code == 200
        assert module.headers["content-type"].startswith("text/javascript")

    assert "window.location.origin" in module_responses["/services/http.js"].text


def test_client_creation_and_retrieval(api_client):
    response = create_client(api_client)

    assert response.status_code == 201
    created = response.json()
    assert created["name"] == "Vitor Costa"
    assert created["addresses"] == [
        {
            "zipcode": "88101000",
            "houseNumber": "123",
            "complement": "Apartamento 302",
        }
    ]
    assert created["debts"] == []
    assert api_client.get("/clients").json() == [created]
    assert api_client.get(f"/clients/{created['id']}").json() == created
    assert api_client.get(f"/clients/{created['id']}/debts").json() == []


@pytest.mark.parametrize(
    "payload",
    [
        {"cpf": "52998224725", "email": "vitor@example.com"},
        {"name": "Vitor", "email": "vitor@example.com"},
        {"name": "Vitor", "cpf": "52998224725"},
        {"name": "", "cpf": "52998224725", "email": "vitor@example.com"},
        {"name": "Vitor", "cpf": "123", "email": "vitor@example.com"},
        {"name": "Vitor", "cpf": "1234567890a", "email": "vitor@example.com"},
        {"name": "Vitor", "cpf": "52998224725", "email": "inválido"},
        {
            "name": "Vitor",
            "cpf": "52998224725",
            "email": "vitor@example.com",
            "addresses": [{"zipcode": "1234"}],
        },
    ],
)
def test_invalid_client_returns_400(api_client, payload):
    response = api_client.post("/clients", json=payload)

    assert response.status_code == 400
    assert "message" in response.json()


@pytest.mark.parametrize("cpf", ["12345678900", "00000000000"])
def test_client_accepts_eleven_digits_without_checksum_validation(api_client, cpf):
    response = create_client(api_client, cpf=cpf)

    assert response.status_code == 201
    assert response.json()["cpf"] == cpf


@pytest.mark.parametrize(
    "field,value",
    [
        ("cpf", "52998224725"),
        ("email", "vitor@example.com"),
    ],
)
def test_duplicate_client_returns_409(api_client, field, value):
    assert create_client(api_client).status_code == 201

    response = create_client(
        api_client,
        name="Outra pessoa",
        cpf=value if field == "cpf" else "11144477735",
        email=value if field == "email" else "outra@example.com",
    )

    assert response.status_code == 409
    assert "message" in response.json()


def test_unknown_client_returns_404(api_client):
    assert api_client.get("/clients/id-inexistente").status_code == 404
    assert api_client.get("/clients/id-inexistente/debts").status_code == 404
    assert (
        api_client.post(
            "/clients/id-inexistente/debts",
            json={
                "amount": 10,
                "description": "Dívida",
                "status": "PENDING",
            },
        ).status_code
        == 404
    )


def test_create_and_list_client_debts(api_client):
    client = create_client(api_client).json()
    response = create_debt(api_client, client["id"])

    assert response.status_code == 201
    debt = response.json()
    assert debt["clientId"] == client["id"]
    assert Decimal(debt["amount"]) == Decimal("1500.50")
    assert debt["description"] == "Empréstimo pessoal"
    assert debt["status"] == "PENDING"
    assert debt["lawsuitNumber"] == "12345"
    assert debt["receiptUrl"] is None
    assert api_client.get(f"/clients/{client['id']}/debts").json() == [debt]
    assert api_client.get(f"/debts/{debt['id']}").json() == debt
    assert api_client.get(f"/clients/{client['id']}").json()["debts"] == [debt]


def test_list_clients_loads_related_records_once(api_client, monkeypatch):
    first_client = create_client(api_client).json()
    create_client(
        api_client,
        cpf="11144477735",
        email="other@example.com",
        addresses=[],
    )
    create_debt(api_client, first_client["id"])

    db = api_client.app.state.db
    calls = {"addresses": 0, "debts": 0}
    get_addresses = db.get_enderecos
    get_debts = db.get_dividas

    def counted_addresses():
        calls["addresses"] += 1
        return get_addresses()

    def counted_debts():
        calls["debts"] += 1
        return get_debts()

    monkeypatch.setattr(db, "get_enderecos", counted_addresses)
    monkeypatch.setattr(db, "get_dividas", counted_debts)

    response = api_client.get("/clients")

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.json()[0]["debts"][0]["clientId"] == first_client["id"]
    assert calls == {"addresses": 1, "debts": 1}


def test_app_instances_use_isolated_json_files(tmp_path):
    first_app = create_app(tmp_path / "first")
    second_app = create_app(tmp_path / "second")

    with TestClient(first_app) as first_client:
        assert create_client(first_client).status_code == 201
    with TestClient(second_app) as second_client:
        assert second_client.get("/clients").json() == []


@pytest.mark.parametrize(
    "payload",
    [
        {"description": "Dívida", "status": "PENDING"},
        {"amount": 10, "status": "PENDING"},
        {"amount": 10, "description": "Dívida"},
        {"amount": 0, "description": "Dívida", "status": "PENDING"},
        {"amount": 10, "description": "", "status": "PENDING"},
        {"amount": 10, "description": "Dívida", "status": "INVALID"},
    ],
)
def test_invalid_debt_returns_400(api_client, payload):
    client = create_client(api_client).json()

    response = api_client.post(
        f"/clients/{client['id']}/debts",
        json=payload,
    )

    assert response.status_code == 400


def test_patch_debt_and_reject_invalid_updates(api_client):
    client = create_client(api_client).json()
    debt = create_debt(api_client, client["id"]).json()
    response = api_client.patch(
        f"/debts/{debt['id']}",
        json={"status": "PAID", "lawsuitNumber": None},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "PAID"
    assert response.json()["lawsuitNumber"] is None
    assert api_client.patch(f"/debts/{debt['id']}", json={}).status_code == 400
    assert (
        api_client.patch(
            f"/debts/{debt['id']}",
            json={"amount": -1},
        ).status_code
        == 400
    )
    assert (
        api_client.patch(
            f"/debts/{debt['id']}",
            json={"status": None},
        ).status_code
        == 400
    )


def test_unknown_debt_returns_404(api_client):
    assert api_client.get("/debts/id-inexistente").status_code == 404
    assert api_client.patch("/debts/id-inexistente", json={"status": "PAID"}).status_code == 404
    assert api_client.delete("/debts/id-inexistente").status_code == 404


def test_delete_debt_returns_204(api_client):
    client = create_client(api_client).json()
    debt = create_debt(api_client, client["id"]).json()

    response = api_client.delete(f"/debts/{debt['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert api_client.get(f"/debts/{debt['id']}").status_code == 404


def test_upload_and_download_pdf_receipt(api_client):
    client = create_client(api_client).json()
    debt = create_debt(api_client, client["id"]).json()
    pdf = b"%PDF-1.4\nsample receipt\n%%EOF"

    response = api_client.post(
        f"/debts/{debt['id']}/receipt",
        files={"file": ("receipt.pdf", pdf, "application/pdf")},
    )

    assert response.status_code == 200
    assert response.json()["receiptUrl"] == f"/debts/{debt['id']}/receipt"
    download = api_client.get(f"/debts/{debt['id']}/receipt")
    assert download.status_code == 200
    assert download.headers["content-type"] == "application/pdf"
    assert download.content == pdf


@pytest.mark.parametrize(
    "filename,content,content_type",
    [
        ("empty.pdf", b"", "application/pdf"),
        ("not-a-pdf.pdf", b"not a pdf", "application/pdf"),
        ("receipt.txt", b"%PDF-1.4", "text/plain"),
    ],
)
def test_invalid_receipt_returns_400(
    api_client,
    filename,
    content,
    content_type,
):
    client = create_client(api_client).json()
    debt = create_debt(api_client, client["id"]).json()

    response = api_client.post(
        f"/debts/{debt['id']}/receipt",
        files={"file": (filename, content, content_type)},
    )

    assert response.status_code == 400


def test_receipt_larger_than_limit_returns_413(api_client):
    client = create_client(api_client).json()
    debt = create_debt(api_client, client["id"]).json()
    content = b"%PDF-" + b"0" * MAX_RECEIPT_BYTES

    response = api_client.post(
        f"/debts/{debt['id']}/receipt",
        files={"file": ("receipt.pdf", content, "application/pdf")},
    )

    assert response.status_code == 413


def test_receipt_at_size_limit_is_accepted(api_client):
    client = create_client(api_client).json()
    debt = create_debt(api_client, client["id"]).json()
    header = b"%PDF-1.4"
    content = header + b"0" * (MAX_RECEIPT_BYTES - len(header))

    response = api_client.post(
        f"/debts/{debt['id']}/receipt",
        files={"file": ("receipt.pdf", content, "application/pdf")},
    )

    assert response.status_code == 200


def test_missing_receipt_and_unknown_debt_return_404(api_client):
    client = create_client(api_client).json()
    debt = create_debt(api_client, client["id"]).json()

    assert api_client.get(f"/debts/{debt['id']}/receipt").status_code == 404
    assert api_client.get("/debts/id-inexistente/receipt").status_code == 404
    assert api_client.post(f"/debts/{debt['id']}/receipt").status_code == 400
    assert (
        api_client.post(
            "/debts/id-inexistente/receipt",
            files={"file": ("receipt.pdf", b"%PDF-1.4", "application/pdf")},
        ).status_code
        == 404
    )
