const CACHE_KEY = "clients_debts_cache";
const CACHE_TTL_MS = 24 * 60 * 60 * 1000;

export function readCachedClients() {
    const storedCache = localStorage.getItem(CACHE_KEY);
    if (storedCache === null) return [];

    const cache = JSON.parse(storedCache);
    if (Array.isArray(cache)) {
        saveCachedClients(cache);
        return cache;
    }
    if (
        !cache
        || typeof cache !== "object"
        || !Array.isArray(cache.clients)
        || !Number.isFinite(cache.expiresAt)
    ) {
        throw new Error("O cache local de clientes está em formato inválido.");
    }
    if (cache.expiresAt <= Date.now()) {
        clearCachedClients();
        return [];
    }
    return cache.clients;
}

export function saveCachedClients(clients) {
    if (!Array.isArray(clients)) {
        throw new TypeError("Os dados do cache de clientes devem ser uma lista.");
    }
    localStorage.setItem(
        CACHE_KEY,
        JSON.stringify({
            clients,
            expiresAt: Date.now() + CACHE_TTL_MS
        })
    );
    return clients;
}

export function clearCachedClients() {
    localStorage.removeItem(CACHE_KEY);
}

export function upsertCachedClient(clients, updatedClient) {
    const updatedClients = [...clients];
    const index = updatedClients.findIndex(
        (client) => client.id === updatedClient.id
    );
    if (index === -1) {
        updatedClients.push(updatedClient);
    } else {
        updatedClients[index] = updatedClient;
    }
    return saveCachedClients(updatedClients);
}

export function upsertCachedDebt(clients, clientId, updatedDebt) {
    let clientFound = false;
    const updatedClients = clients.map((client) => {
        if (client.id !== clientId) return client;

        clientFound = true;
        const debts = (client.debts || []).filter(
            (debt) => debt.id !== updatedDebt.id
        );
        return { ...client, debts: [...debts, updatedDebt] };
    });

    if (!clientFound) {
        throw new Error("O cliente não está disponível no cache local.");
    }
    return saveCachedClients(updatedClients);
}

export function removeCachedDebt(clients, debtId) {
    const updatedClients = clients.map((client) => ({
        ...client,
        debts: (client.debts || []).filter((debt) => debt.id !== debtId)
    }));
    return saveCachedClients(updatedClients);
}
