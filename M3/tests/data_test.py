import json
from concurrent.futures import ThreadPoolExecutor

import pytest

from decimal import Decimal

from src.data import JsonData


@pytest.fixture
def db(tmp_path):
    return JsonData(tmp_path / "database")


@pytest.fixture
def cliente():
    return {
        "nome": "Vitor Costa",
        "cpf": "12345678900",
        "email": "vitor@email.com",
        "enderecos_ids": [],
    }


@pytest.fixture
def endereco():
    return {
        "cep": "88101000",
        "numero": "123",
        "complemento": "Apartamento 302",
    }


@pytest.fixture
def divida():
    return {
        "valor": Decimal("1500.00"),
        "objeto": "Empréstimo pessoal",
        "situacao": "Pendente",
        "numero_processo": None,
        "comprovante": None,
    }


def test_criar_arquivo_json(db):
    assert db.file.exists()

    data = json.loads(db.file.read_text(encoding="utf-8"))

    assert data == {
        "clientes": [],
        "enderecos": [],
        "dividas": []
    }


def test_criar_diretorio_inexistente(tmp_path):
    path = tmp_path / "novo" / "database"

    db = JsonData(path)

    assert path.exists()
    assert db.file.exists()


def test_preservar_arquivo_existente(tmp_path):
    path = tmp_path / "database"
    path.mkdir()

    original = {
        "clientes": [],
        "enderecos": [],
        "dividas": []
    }

    file = path / "data.json"
    file.write_text(json.dumps(original), encoding="utf-8")

    db = JsonData(path)

    assert db.file.exists()
    assert db._load() == original


def test_criar_cliente(db, cliente):
    cliente_id = db.create_cliente(cliente)

    assert cliente_id is not None

    result = db.get_cliente(cliente_id)

    assert result is not None
    assert result["nome"] == cliente["nome"]
    assert result["cpf"] == cliente["cpf"]
    assert result["email"] == cliente["email"]


def test_listar_clientes(db, cliente):
    db.create_cliente(cliente)

    clientes = db.get_clientes()

    assert len(clientes) == 1
    assert clientes[0]["nome"] == cliente["nome"]


def test_atualizar_cliente(db, cliente):
    cliente_id = db.create_cliente(cliente)

    result = db.update_cliente(
        cliente_id,
        {"email": "novo@email.com"}
    )

    assert result is True
    assert db.get_cliente(cliente_id)["email"] == "novo@email.com"


def test_remover_cliente(db, cliente):
    cliente_id = db.create_cliente(cliente)

    result = db.delete_cliente(cliente_id)

    assert result is True
    assert db.get_cliente(cliente_id) is None
    assert db.get_clientes() == []


def test_criar_endereco(db, endereco):
    endereco_id = db.create_endereco(endereco)

    result = db.get_endereco(endereco_id)

    assert result is not None
    assert result["cep"] == endereco["cep"]
    assert result["numero"] == endereco["numero"]
    assert result["complemento"] == endereco["complemento"]


def test_listar_enderecos(db, endereco):
    db.create_endereco(endereco)

    enderecos = db.get_enderecos()

    assert len(enderecos) == 1


def test_atualizar_endereco(db, endereco):
    endereco_id = db.create_endereco(endereco)

    result = db.update_endereco(
        endereco_id,
        {"numero": "456"}
    )

    assert result is True
    assert db.get_endereco(endereco_id)["numero"] == "456"


def test_remover_endereco(db, endereco):
    endereco_id = db.create_endereco(endereco)

    result = db.delete_endereco(endereco_id)

    assert result is True
    assert db.get_endereco(endereco_id) is None
    assert db.get_enderecos() == []

def test_criar_divida(db, cliente, endereco, divida):
    cliente_id = db.create_cliente(cliente)
    endereco_id = db.create_endereco(endereco)

    divida_id = db.create_divida(
        divida,
        cliente_id,
        endereco_id
    )

    result = db.get_divida(divida_id)

    assert result is not None
    assert result["cliente_id"] == cliente_id
    assert result["endereco_id"] == endereco_id
    assert result["valor"] == "1500.00"
    assert result["objeto"] == divida["objeto"]
    assert result["situacao"] == "Pendente"


def test_criar_divida_sem_endereco(db, cliente, divida):
    cliente_id = db.create_cliente(cliente)

    divida_id = db.create_divida(
        divida,
        cliente_id
    )

    result = db.get_divida(divida_id)

    assert result is not None
    assert result["cliente_id"] == cliente_id
    assert result["endereco_id"] is None


def test_listar_dividas(db, cliente, divida):
    cliente_id = db.create_cliente(cliente)

    db.create_divida(divida, cliente_id)

    dividas = db.get_dividas()

    assert len(dividas) == 1


def test_atualizar_divida(db, cliente, divida):
    cliente_id = db.create_cliente(cliente)

    divida_id = db.create_divida(divida, cliente_id)

    result = db.update_divida(
        divida_id,
        {"situacao": "Pago"}
    )

    assert result is True
    assert db.get_divida(divida_id)["situacao"] == "Pago"


def test_remover_divida(db, cliente, divida):
    cliente_id = db.create_cliente(cliente)

    divida_id = db.create_divida(divida, cliente_id)

    result = db.delete_divida(divida_id)

    assert result is True
    assert db.get_divida(divida_id) is None
    assert db.get_dividas() == []

@pytest.mark.parametrize(
    "collection",
    ["cliente", "endereco", "divida"]
)
def test_buscar_registro_inexistente(db, collection):
    method = getattr(db, f"get_{collection}")

    assert method("id-inexistente") is None


@pytest.mark.parametrize(
    "collection",
    ["cliente", "endereco", "divida"]
)
def test_atualizar_registro_inexistente(db, collection):
    method = getattr(db, f"update_{collection}")

    assert method("id-inexistente", {"nome": "Teste"}) is False


@pytest.mark.parametrize(
    "collection",
    ["cliente", "endereco", "divida"]
)
def test_remover_registro_inexistente(db, collection):
    method = getattr(db, f"delete_{collection}")

    assert method("id-inexistente") is False


def test_persistencia_dos_dados(tmp_path, cliente):
    path = tmp_path / "database"

    db1 = JsonData(path)

    cliente_id = db1.create_cliente(cliente)
    
    db2 = JsonData(path)

    result = db2.get_cliente(cliente_id)

    assert result is not None
    assert result["nome"] == cliente["nome"]
    assert result["email"] == cliente["email"]


def test_concurrent_creates_from_multiple_instances_are_not_lost(tmp_path):
    path = tmp_path / "shared-database"
    databases = [JsonData(path), JsonData(path)]

    def create_client(index):
        database = databases[index % len(databases)]
        return database.create_cliente({
            "nome": f"Cliente {index}",
            "cpf": f"{index:011d}",
            "email": f"cliente{index}@example.com",
        })

    with ThreadPoolExecutor(max_workers=8) as executor:
        client_ids = list(executor.map(create_client, range(40)))

    assert len(set(client_ids)) == 40
    assert len(databases[0].get_clientes()) == 40


def test_failed_json_save_preserves_previous_file(db):
    original = {
        "clientes": [{"id": "existing"}],
        "enderecos": [],
        "dividas": [],
    }
    db._save(original)

    with pytest.raises(TypeError, match="Tipo não serializável"):
        db._save({
            "clientes": [object()],
            "enderecos": [],
            "dividas": [],
        })

    assert db._load() == original
    assert list(db.path.glob(f".{db.file.name}.*.tmp")) == []
