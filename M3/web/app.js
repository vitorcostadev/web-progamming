import { clientService } from "./services/client-service.js";
import { debtService } from "./services/debt-service.js";
import { NetworkError } from "./services/http.js";
import {
    readCachedClients,
    clearCachedClients,
    removeCachedDebt,
    saveCachedClients,
    upsertCachedClient,
    upsertCachedDebt
} from "./storage/client-cache.js";
import { renderDebtsTable } from "./ui/debts-table.js";
import { validateDebtForm } from "./ui/form-validation.js";

const form = document.getElementById("debtForm");
const tableBody = document.getElementById("debtsTableBody");
const statusBanner = document.getElementById("statusBanner");
const errorBox = document.getElementById("errorBox");
const clearCacheButton = document.getElementById("clearCacheButton");

let cachedClients = [];

function setServerOffline() {
    statusBanner.textContent = "Servidor indisponível — Exibindo dados em cache";
    statusBanner.className = "banner offline";
}

function showError(message) {
    errorBox.textContent = message;
    errorBox.style.display = "block";
}

function hideError() {
    errorBox.style.display = "none";
}

function showRequestError(error, fallbackMessage) {
    if (error instanceof NetworkError) {
        setServerOffline();
    }
    showError(error.message || fallbackMessage);
}

async function loadData() {
    try {
        cachedClients = readCachedClients();
    } catch (error) {
        cachedClients = [];
        showError(error.message);
    }
    renderDebtsTable(tableBody, cachedClients, deleteDebt);

    let clients;
    try {
        clients = await clientService.list();
    } catch {
        setServerOffline();
        return;
    }

    try {
        cachedClients = saveCachedClients(clients);
        hideError();
    } catch (error) {
        cachedClients = clients;
        showError(`Não foi possível atualizar o cache local: ${error.message}`);
    }

    statusBanner.textContent = "Online — Dados sincronizados com o servidor";
    statusBanner.className = "banner online";
    renderDebtsTable(tableBody, cachedClients, deleteDebt);
}

function validateForm() {
    return validateDebtForm({
        name: document.getElementById("name").value,
        cpf: document.getElementById("cpf").value.trim(),
        email: document.getElementById("email").value.trim(),
        emailValid: document.getElementById("email").validity.valid,
        zipcode: document.getElementById("zipcode").value.trim(),
        amount: parseFloat(document.getElementById("amount").value),
        description: document.getElementById("description").value,
        status: document.getElementById("status").value,
        file: document.getElementById("receiptFile").files[0]
    });
}

async function handleFormSubmit(event) {
    event.preventDefault();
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
        ? [{
            zipcode: zipcode || null,
            houseNumber: houseNumber || null,
            complement: complement || null
        }]
        : [];

    try {
        let client = cachedClients.find((item) => item.cpf === cpf);
        if (!client) {
            client = await clientService.create({
                name: document.getElementById("name").value.trim(),
                cpf,
                email: document.getElementById("email").value.trim(),
                addresses
            });
            cachedClients = upsertCachedClient(cachedClients, client);
        }

        let debt = await debtService.create(client.id, {
            amount: parseFloat(document.getElementById("amount").value),
            description: document.getElementById("description").value.trim(),
            status: document.getElementById("status").value,
            lawsuitNumber:
                document.getElementById("lawsuitNumber").value.trim() || null
        });
        cachedClients = upsertCachedDebt(cachedClients, client.id, debt);

        const receiptFile = document.getElementById("receiptFile").files[0];
        if (receiptFile) {
            debt = await debtService.uploadReceipt(debt.id, receiptFile);
            cachedClients = upsertCachedDebt(cachedClients, client.id, debt);
        }

        form.reset();
        await loadData();
    } catch (error) {
        showRequestError(error, "Não foi possível salvar os dados.");
    }
}

async function deleteDebt(debtId) {
    hideError();
    try {
        await debtService.delete(debtId);
        cachedClients = removeCachedDebt(cachedClients, debtId);
        await loadData();
    } catch (error) {
        showRequestError(error, "Não foi possível excluir a dívida.");
    }
}

function handleClearCache() {
    try {
        clearCachedClients();
        cachedClients = [];
        renderDebtsTable(tableBody, cachedClients, deleteDebt);
        statusBanner.textContent = "Cache local limpo.";
        statusBanner.className = "banner";
        hideError();
    } catch (error) {
        showError(`Não foi possível limpar o cache local: ${error.message}`);
    }
}

form.addEventListener("submit", handleFormSubmit);
clearCacheButton.addEventListener("click", handleClearCache);
loadData();
