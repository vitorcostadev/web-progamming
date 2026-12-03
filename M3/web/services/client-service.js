import { jsonRequest, requestJson } from "./http.js";

export const clientService = {
    list: () => requestJson("/clients"),
    create: (client) => requestJson(
        "/clients",
        jsonRequest("POST", client)
    )
};
