export const MAX_RECEIPT_BYTES = 5 * 1024 * 1024;

function isAsciiDigits(value, expectedLength) {
    return value.length === expectedLength
        && [...value].every((character) => character >= "0" && character <= "9");
}

export function validateDebtForm({
    name,
    cpf,
    email,
    emailValid,
    zipcode,
    amount,
    description,
    status,
    file
}) {
    if (!name.trim()) return "O nome do cliente é obrigatório.";
    if (!isAsciiDigits(cpf, 11)) {
        return "O CPF deve conter exatamente 11 dígitos numéricos.";
    }
    if (!email.trim() || !emailValid) {
        return "Informe um e-mail válido.";
    }
    if (zipcode && !isAsciiDigits(zipcode, 8)) {
        return "O CEP deve conter 8 dígitos numéricos.";
    }
    if (isNaN(amount) || amount <= 0) {
        return "O valor da dívida deve ser maior que zero.";
    }
    if (!description.trim()) {
        return "O objeto (descrição) da dívida é obrigatório.";
    }
    if (!["PENDING", "PAID"].includes(status)) {
        return "Selecione uma situação válida para a dívida.";
    }
    if (file && file.type !== "application/pdf") {
        return "O comprovante deve ser um arquivo PDF.";
    }
    if (file && file.size > MAX_RECEIPT_BYTES) {
        return "O comprovante deve ter no máximo 5 MB.";
    }
    return null;
}
