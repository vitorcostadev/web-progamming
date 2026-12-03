import assert from "node:assert/strict";
import test from "node:test";

import { validateDebtForm } from "../web/ui/form-validation.js";

const validForm = {
    name: "Vitor Costa",
    cpf: "52998224725",
    email: "vitor@example.com",
    emailValid: true,
    zipcode: "",
    amount: 1500,
    description: "Empréstimo pessoal",
    status: "PENDING",
    file: undefined
};

test("accepts a complete form with a valid status", () => {
    assert.equal(validateDebtForm(validForm), null);
});

for (const [field, value] of [
    ["name", " "],
    ["cpf", ""],
    ["email", ""],
    ["amount", Number.NaN],
    ["description", " "],
    ["status", ""]
]) {
    test(`rejects a missing required field: ${field}`, () => {
        assert.notEqual(
            validateDebtForm({ ...validForm, [field]: value }),
            null
        );
    });
}

test("rejects a status not supported by the API", () => {
    assert.notEqual(
        validateDebtForm({ ...validForm, status: "UNKNOWN" }),
        null
    );
});

test("accepts eleven numeric CPF digits without checksum validation", () => {
    assert.equal(
        validateDebtForm({ ...validForm, cpf: "12345678900" }),
        null
    );
    assert.equal(
        validateDebtForm({ ...validForm, cpf: "00000000000" }),
        null
    );
});

test("rejects non-numeric CPF characters", () => {
    assert.notEqual(
        validateDebtForm({ ...validForm, cpf: "1234567890a" }),
        null
    );
});

test("rejects invalid email and ZIP code values", () => {
    assert.notEqual(
        validateDebtForm({ ...validForm, emailValid: false }),
        null
    );
    assert.notEqual(
        validateDebtForm({ ...validForm, zipcode: "12A45678" }),
        null
    );
});

test("rejects a receipt above the configured size limit", () => {
    assert.notEqual(
        validateDebtForm({
            ...validForm,
            file: { type: "application/pdf", size: 5 * 1024 * 1024 + 1 }
        }),
        null
    );
});

test("accepts a receipt exactly at the configured size limit", () => {
    assert.equal(
        validateDebtForm({
            ...validForm,
            file: { type: "application/pdf", size: 5 * 1024 * 1024 }
        }),
        null
    );
});
