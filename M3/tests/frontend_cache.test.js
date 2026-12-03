import assert from "node:assert/strict";
import test from "node:test";

import {
    clearCachedClients,
    readCachedClients,
    saveCachedClients
} from "../web/storage/client-cache.js";

const CACHE_KEY = "clients_debts_cache";
const CACHE_TTL_MS = 24 * 60 * 60 * 1000;

function createStorage() {
    const values = new Map();
    globalThis.localStorage = {
        getItem(key) {
            return values.get(key) ?? null;
        },
        setItem(key, value) {
            values.set(key, value);
        },
        removeItem(key) {
            values.delete(key);
        }
    };
    return values;
}

test("cached clients expire after one day and are removed", () => {
    const storage = createStorage();
    const originalNow = Date.now;
    const clients = [{ id: "client-1", cpf: "52998224725" }];
    Date.now = () => 1000;

    try {
        saveCachedClients(clients);
        assert.equal(
            JSON.parse(storage.get(CACHE_KEY)).expiresAt,
            1000 + CACHE_TTL_MS
        );
        assert.deepEqual(readCachedClients(), clients);

        Date.now = () => 1000 + CACHE_TTL_MS;
        assert.deepEqual(readCachedClients(), []);
        assert.equal(storage.has(CACHE_KEY), false);
    } finally {
        Date.now = originalNow;
    }
});

test("legacy cache can be read and explicitly cleared", () => {
    const storage = createStorage();
    const originalNow = Date.now;
    const clients = [{ id: "client-1" }];
    storage.set(CACHE_KEY, JSON.stringify(clients));
    Date.now = () => 1000;

    try {
        assert.deepEqual(readCachedClients(), clients);
        assert.deepEqual(JSON.parse(storage.get(CACHE_KEY)).clients, clients);

        clearCachedClients();
        assert.equal(storage.has(CACHE_KEY), false);
    } finally {
        Date.now = originalNow;
    }
});
