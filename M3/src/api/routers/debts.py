from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response

from src.api.dependencies import DatabaseDependency
from src.api.schemas import DebtPatch, DebtResponse
from src.api.serializers import debt_response, status_to_storage
from src.data import JsonData


router = APIRouter(prefix="/debts", tags=["debts"])

MAX_RECEIPT_BYTES = 5 * 1024 * 1024


def _get_debt(db: JsonData, debt_id: str) -> dict:
    debt = db.get_divida(debt_id)
    if debt is None:
        raise HTTPException(status_code=404, detail="Dívida não encontrada.")
    return debt


@router.get("/{debt_id}", response_model=DebtResponse)
def get_debt(debt_id: str, db: DatabaseDependency) -> DebtResponse:
    return debt_response(_get_debt(db, debt_id))


@router.patch("/{debt_id}", response_model=DebtResponse)
def update_debt(
    debt_id: str,
    payload: DebtPatch,
    db: DatabaseDependency,
) -> DebtResponse:
    _get_debt(db, debt_id)
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(
            status_code=400,
            detail="Informe ao menos um campo para atualizar.",
        )
    for field in ("amount", "description", "status"):
        if field in changes and changes[field] is None:
            raise HTTPException(
                status_code=400,
                detail=f"O campo {field} não pode ser nulo.",
            )

    storage_changes: dict[str, object] = {}
    if "amount" in changes:
        storage_changes["valor"] = changes["amount"]
    if "description" in changes:
        storage_changes["objeto"] = changes["description"]
    if "status" in changes:
        storage_changes["situacao"] = status_to_storage(changes["status"])
    if "lawsuitNumber" in changes:
        storage_changes["numero_processo"] = changes["lawsuitNumber"]
    db.update_divida(debt_id, storage_changes)
    return debt_response(_get_debt(db, debt_id))


@router.delete("/{debt_id}", status_code=204)
def delete_debt(debt_id: str, db: DatabaseDependency) -> Response:
    debt = _get_debt(db, debt_id)
    db.delete_divida(debt_id)
    if debt.get("comprovante"):
        (db.path / "receipts" / f"{debt_id}.pdf").unlink(missing_ok=True)
    return Response(status_code=204)


@router.post("/{debt_id}/receipt")
async def upload_receipt(
    debt_id: str,
    db: DatabaseDependency,
    file: UploadFile = File(...),
) -> DebtResponse:
    _get_debt(db, debt_id)
    if file.size is not None and file.size > MAX_RECEIPT_BYTES:
        raise HTTPException(
            status_code=413,
            detail="O comprovante deve ter no máximo 5 MB.",
        )
    content = await file.read(MAX_RECEIPT_BYTES + 1)
    if len(content) > MAX_RECEIPT_BYTES:
        raise HTTPException(
            status_code=413,
            detail="O comprovante deve ter no máximo 5 MB.",
        )
    if (
        not content
        or file.content_type != "application/pdf"
        or not file.filename
        or Path(file.filename).suffix.casefold() != ".pdf"
        or not content.startswith(b"%PDF-")
    ):
        raise HTTPException(
            status_code=400,
            detail="Envie um arquivo PDF não vazio.",
        )

    receipt_dir = db.path / "receipts"
    receipt_dir.mkdir(parents=True, exist_ok=True)
    receipt_path = receipt_dir / f"{debt_id}.pdf"
    receipt_path.write_bytes(content)
    db.update_divida(debt_id, {"comprovante": receipt_path.name})
    return debt_response(_get_debt(db, debt_id))


@router.get("/{debt_id}/receipt")
def get_receipt(
    debt_id: str,
    db: DatabaseDependency,
) -> FileResponse:
    debt = _get_debt(db, debt_id)
    receipt_path = db.path / "receipts" / f"{debt_id}.pdf"
    if not debt.get("comprovante") or not receipt_path.is_file():
        raise HTTPException(status_code=404, detail="Comprovante não encontrado.")
    return FileResponse(
        receipt_path,
        media_type="application/pdf",
        headers={"Content-Disposition": f'inline; filename="{debt_id}.pdf"'},
    )
