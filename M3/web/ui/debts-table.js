export function renderDebtsTable(tableBody, clients, onDelete) {
    tableBody.replaceChildren();

    clients.forEach((client) => {
        (client.debts || []).forEach((debt) => {
            const row = document.createElement("tr");
            const cells = [
                client.name,
                client.cpf,
                debt.description,
                `R$ ${Number(debt.amount).toFixed(2)}`,
                debt.status === "PAID" ? "Pago" : "Pendente",
                debt.lawsuitNumber || "—"
            ];

            cells.forEach((value) => {
                const cell = document.createElement("td");
                cell.textContent = String(value ?? "");
                row.appendChild(cell);
            });

            const receiptCell = document.createElement("td");
            if (debt.receiptUrl) {
                const link = document.createElement("a");
                link.href = debt.receiptUrl;
                link.target = "_blank";
                link.rel = "noopener noreferrer";
                link.textContent = "Abrir PDF";
                receiptCell.appendChild(link);
            } else {
                receiptCell.textContent = "—";
            }
            row.appendChild(receiptCell);

            const actionsCell = document.createElement("td");
            const deleteButton = document.createElement("button");
            deleteButton.className = "btn-del";
            deleteButton.textContent = "Excluir";
            deleteButton.addEventListener("click", () => onDelete(debt.id));
            actionsCell.appendChild(deleteButton);
            row.appendChild(actionsCell);

            tableBody.appendChild(row);
        });
    });
}
