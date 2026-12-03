const API_URL = window.location.origin;

export class NetworkError extends Error {
    constructor() {
        super("Servidor indisponível. Não foi possível concluir a operação.");
        this.name = "NetworkError";
    }
}

export async function requestJson(path, options = {}) {
    let response;
    try {
        response = await fetch(`${API_URL}${path}`, options);
    } catch {
        throw new NetworkError();
    }

    if (response.status === 204) {
        if (!response.ok) {
            throw new Error(`Falha na requisição (${response.status}).`);
        }
        return null;
    }

    const contentType = response.headers.get("content-type") || "";
    if (!contentType.includes("application/json")) {
        throw new Error("O servidor retornou uma resposta que não é JSON.");
    }

    const data = await response.json();
    if (!response.ok) {
        throw new Error(data.message || `Falha na requisição (${response.status}).`);
    }
    return data;
}

export function jsonRequest(method, body) {
    return {
        method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body)
    };
}
