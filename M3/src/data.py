import json
import os
import tempfile
from dataclasses import asdict, is_dataclass
from decimal import Decimal
from enum import Enum
from pathlib import Path
from threading import RLock
from uuid import uuid4

FILE = "data.json"

class JsonData:

    COLLECTIONS = ("clientes", "enderecos", "dividas")
    _path_locks = {}
    _path_locks_guard = RLock()

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.mkdir(parents=True, exist_ok=True)
        self.file = self.path / FILE
        resolved_file = self.file.resolve()
        with self._path_locks_guard:
            self._lock = self._path_locks.setdefault(resolved_file, RLock())

        if not self.file.exists():
            self._save({
                "clientes": [],
                "enderecos": [],
                "dividas": []
            })


    def _load(self) -> dict:
        with self._lock:
            with self.file.open("r", encoding="utf-8") as file:
                return json.load(file)

    def _save(self, data: dict) -> None:
        temporary_path = None
        with self._lock:
            try:
                with tempfile.NamedTemporaryFile(
                    mode="w",
                    encoding="utf-8",
                    dir=self.path,
                    prefix=f".{self.file.name}.",
                    suffix=".tmp",
                    delete=False,
                ) as file:
                    temporary_path = Path(file.name)
                    json.dump(
                        data,
                        file,
                        indent=4,
                        ensure_ascii=False,
                        default=self._json_default,
                    )
                    file.flush()
                    os.fsync(file.fileno())
                os.replace(temporary_path, self.file)
            finally:
                if temporary_path is not None:
                    temporary_path.unlink(missing_ok=True)

    @staticmethod
    def _json_default(obj):
        if isinstance(obj, Enum):
            return obj.value
        if isinstance(obj, Decimal):
            return str(obj)
        raise TypeError(f"Tipo não serializável: {type(obj)}")

    @staticmethod
    def _to_dict(obj) -> dict:
        if is_dataclass(obj):
            return asdict(obj)  # type: ignore[arg-type]
        if isinstance(obj, dict):
            return obj.copy()
        raise TypeError("Esperado um dataclass ou dict.")


    def _create(self, collection: str, obj) -> str:
        with self._lock:
            data = self._load()
            record = self._to_dict(obj)
            record["id"] = str(uuid4())
            data[collection].append(record)
            self._save(data)
            return record["id"]

    def _get(self, collection: str, record_id: str):
        with self._lock:
            data = self._load()
            return next(
                (item for item in data[collection] if item["id"] == record_id),
                None,
            )

    def _get_all(self, collection: str) -> list:
        with self._lock:
            return self._load()[collection]

    def _update(self, collection: str, record_id: str, changes: dict) -> bool:
        with self._lock:
            data = self._load()
            for item in data[collection]:
                if item["id"] == record_id:
                    item.update(changes)
                    self._save(data)
                    return True
            return False

    def _delete(self, collection: str, record_id: str) -> bool:
        with self._lock:
            data = self._load()
            for index, item in enumerate(data[collection]):
                if item["id"] == record_id:
                    del data[collection][index]
                    self._save(data)
                    return True
            return False

    def create_cliente(self, cliente: dict) -> str:
        return self._create("clientes", cliente)

    def get_cliente(self, cliente_id: str):
        return self._get("clientes", cliente_id)

    def get_clientes(self) -> list:
        return self._get_all("clientes")

    def update_cliente(self, cliente_id: str, changes: dict) -> bool:
        return self._update("clientes", cliente_id, changes)

    def delete_cliente(self, cliente_id: str) -> bool:
        return self._delete("clientes", cliente_id)

    def create_endereco(self, endereco) -> str:
        return self._create("enderecos", endereco)

    def get_endereco(self, endereco_id: str):
        return self._get("enderecos", endereco_id)

    def get_enderecos(self) -> list:
        return self._get_all("enderecos")

    def update_endereco(self, endereco_id: str, changes: dict) -> bool:
        return self._update("enderecos", endereco_id, changes)

    def delete_endereco(self, endereco_id: str) -> bool:
        return self._delete("enderecos", endereco_id)

    def create_divida(
        self,
        divida,
        cliente_id: str,
        endereco_id: str | None = None
    ) -> str:

        record = self._to_dict(divida)
        record.pop("cliente", None)
        record.pop("endereco", None)

        record["cliente_id"] = cliente_id
        record["endereco_id"] = endereco_id

        return self._create("dividas", record)

    def get_divida(self, divida_id: str):
        return self._get("dividas", divida_id)

    def get_dividas(self) -> list:
        return self._get_all("dividas")

    def update_divida(self, divida_id: str, changes: dict) -> bool:
        return self._update("dividas", divida_id, changes)

    def delete_divida(self, divida_id: str) -> bool:
        return self._delete("dividas", divida_id)
