import { jsonRequest, requestJson } from "./http.js";

export const debtService = {
    create: (clientId, debt) => requestJson(
        `/clients/${encodeURIComponent(clientId)}/debts`,
        jsonRequest("POST", debt)
    ),
    uploadReceipt: (debtId, file) => {
        const formData = new FormData();
        formData.append("file", file);
        return requestJson(
            `/debts/${encodeURIComponent(debtId)}/receipt`,
            { method: "POST", body: formData }
        );
    },
    delete: (debtId) => requestJson(
        `/debts/${encodeURIComponent(debtId)}`,
        { method: "DELETE" }
    )
};
