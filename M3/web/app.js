const API_URL = "http://localhost:8080";
const CACHE_KEY = "clients_debts_cache";

const form = document.getElementById("debtForm");
const tableBody = document.getElementById("debtsTableBody");
const statusBanner = document.getElementById("statusBanner");
const errorBox = document.getElementById("errorBox");

let cachedClients = [];

async function loadData() {
    try {
        const response = await fetch(`${API_URL}/clients`);
        if (!response.ok) throw new Error("Falha ao consultar servidor");

        cachedClients = await response.json();
        localStorage.setItem(CACHE_KEY, JSON.stringify(cachedClients));

        statusBanner.textContent = "Online — Dados sincronizados com o servidor";
        statusBanner.className = "banner online";
    } catch (err) {
        const localData = localStorage.getItem(CACHE_KEY);
        cachedClients = localData ? JSON.parse(localData) : [];

        statusBanner.textContent = "Servidor indisponível — Exibindo dados em cache";
        statusBanner.className = "banner offline";
    }
    renderTable(cachedClients);
}

function renderTable(clients) {
    tableBody.innerHTML = "";
    clients.forEach((client) => {
        (client.debts || []).forEach((debt) => {
            const tr = document.createElement("tr");
            const pdfLink = debt.receiptUrl
                ? `<a href="${API_URL}/debts/${debt.id}/receipt" target="_blank">Abrir PDF</a>`
                : "—";

            tr.innerHTML = `
                <td>${client.name}</td>
                <td>${client.cpf}</td>
                <td>${debt.description}</td>
                <td>R$ ${Number(debt.amount).toFixed(2)}</td>
                <td>${debt.status === "PAID" ? "Pago" : "Pendente"}</td>
                <td>${debt.lawsuitNumber || "—"}</td>
                <td>${pdfLink}</td>
                <td><button class="btn-del" onclick="deleteDebt(${debt.id})">Excluir</button></td>
            `;
            tableBody.appendChild(tr);
        });
    });
}

function showError(msg) {
    errorBox.textContent = msg;
    errorBox.style.display = "block";
}

function hideError() {
    errorBox.style.display = "none";
}

function validateForm() {
    const name = document.getElementById("name").value.trim();
    const cpf = document.getElementById("cpf").value.trim();
    const email = document.getElementById("email").value.trim();
    const zipcode = document.getElementById("zipcode").value.trim();
    const amount = parseFloat(document.getElementById("amount").value);
    const description = document.getElementById("description").value.trim();
    const file = document.getElementById("receiptFile").files[0];

    if (!name) return "O nome do cliente é obrigatório.";
    if (!/^\d{11}$/.test(cpf)) return "O CPF deve conter exatamente 11 dígitos numéricos.";
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return "Informe um e-mail válido.";
    if (zipcode && !/^\d{8}$/.test(zipcode)) return "O CEP deve conter 8 dígitos numéricos.";
    if (isNaN(amount) || amount <= 0) return "O valor da dívida deve ser maior que zero.";
    if (!description) return "O objeto (descrição) da dívida é obrigatório.";
    if (file && file.type !== "application/pdf") return "O comprovante deve ser um arquivo PDF.";

    return null;
}

form.addEventListener("submit", async (e) => {
    e.preventDefault();
    hideError();

    const validationError = validateForm();
    if (validationError) {
        showError(validationError);
        return;
    }

    const cpf = document.getElementById("cpf").value.trim();
    const zipcode = document.getElementById("zipcode").value.trim();
    const houseNumber = document.getElementById("houseNumber").value.trim();
    const complement = document.getElementById("complement").value.trim();

    const addresses = (zipcode || houseNumber || complement)
        ? [{ zipcode: zipcode || null, houseNumber: houseNumber || null, complement: complement || null }]
        : [];

    try {
        let client = cachedClients.find((c) => c.cpf === cpf);

        if (!client) {
            const clientRes = await fetch(`${API_URL}/clients`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    name: document.getElementById("name").value.trim(),
                    cpf,
                    email: document.getElementById("email").value.trim(),
                    addresses
                })
            });

            if (!clientRes.ok) {
                const errData = await clientRes.json().catch(() => ({}));
                throw new Error(errData.message || "Erro ao cadastrar cliente.");
            }
            client = await clientRes.json();
        }

        const debtRes = await fetch(`${API_URL}/clients/${client.id}/debts`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                amount: parseFloat(document.getElementById("amount").value),
                description: document.getElementById("description").value.trim(),
                status: document.getElementById("status").value,
                lawsuitNumber: document.getElementById("lawsuitNumber").value.trim() || null
            })
        });

        if (!debtRes.ok) {
            const errData = await debtRes.json().catch(() => ({}));
            throw new Error(errData.message || "Erro ao cadastrar dívida.");
        }
        const createdDebt = await debtRes.json();

        const fileInput = document.getElementById("receiptFile");
        if (fileInput.files.length > 0) {
            const formData = new FormData();
            formData.append("file", fileInput.files[0]);

            const uploadRes = await fetch(`${API_URL}/debts/${createdDebt.id}/receipt`, {
                method: "POST",
                body: formData
            });
            if (!uploadRes.ok) throw new Error("Dívida salva, mas houve erro ao enviar o PDF.");
        }

        form.reset();
        await loadData();
    } catch (err) {
        showError(err.message === "Failed to fetch" ? "Servidor offline. Não foi possível salvar." : err.message);
    }
});

async function deleteDebt(id) {
    hideError();
    try {
        const res = await fetch(`${API_URL}/debts/${id}`, { method: "DELETE" });
        if (!res.ok) throw new Error("Erro ao excluir dívida.");
        await loadData();
    } catch (err) {
        showError(err.message === "Failed to fetch" ? "Servidor offline. Não foi possível excluir." : err.message);
    }
}

loadData();