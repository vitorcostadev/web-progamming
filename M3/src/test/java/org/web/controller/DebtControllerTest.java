package org.web.controller;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.mock.web.MockMultipartFile;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;
import org.web.models.Client;
import org.web.models.Debt;
import org.web.repository.ClientRepository;
import org.web.repository.DebtRepository;

import java.math.BigDecimal;
import java.nio.file.Files;
import java.nio.file.Path;

import static org.hamcrest.Matchers.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("test")
class DebtControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @Autowired
    private ObjectMapper objectMapper;

    @Autowired
    private ClientRepository clientRepository;

    @Autowired
    private DebtRepository debtRepository;

    @TempDir
    Path tempDir;

    private Client savedClient;

    @BeforeEach
    void setUp() {
        debtRepository.deleteAll();
        clientRepository.deleteAll();

        Client c = new Client();
        c.setName("Maria Teste");
        c.setCpf("11122233344");
        c.setEmail("maria@teste.com");
        savedClient = clientRepository.save(c);
    }

    private Debt buildValidDebt() {
        Debt d = new Debt();
        d.setAmount(new BigDecimal("150.00"));
        d.setDescription("Conta de água");
        return d;
    }

    @Test
    void postDebt_withValidData_returns201AndStatusPending() throws Exception {
        Debt debt = buildValidDebt();

        mockMvc.perform(post("/clients/{id}/debts", savedClient.getId())
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(debt)))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.id").exists())
                .andExpect(jsonPath("$.status").value("PENDING"))
                .andExpect(jsonPath("$.amount").value(150.00));
    }

    @Test
    void postDebt_forNonExistentClient_returns404() throws Exception {
        Debt debt = buildValidDebt();

        mockMvc.perform(post("/clients/{id}/debts", 99999L)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(debt)))
                .andExpect(status().isNotFound());
    }

    @Test
    void postDebt_withNegativeAmount_returns400() throws Exception {
        Debt debt = buildValidDebt();
        debt.setAmount(new BigDecimal("-50.00"));

        mockMvc.perform(post("/clients/{id}/debts", savedClient.getId())
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(debt)))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.fields.amount").exists());
    }

    @Test
    void postDebt_withZeroAmount_returns400() throws Exception {
        Debt debt = buildValidDebt();
        debt.setAmount(BigDecimal.ZERO);

        mockMvc.perform(post("/clients/{id}/debts", savedClient.getId())
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(debt)))
                .andExpect(status().isBadRequest());
    }

    @Test
    void postDebt_withBlankDescription_returns400() throws Exception {
        Debt debt = buildValidDebt();
        debt.setDescription("");

        mockMvc.perform(post("/clients/{id}/debts", savedClient.getId())
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(debt)))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.fields.description").exists());
    }

    @Test
    void getDebtsByClient_returns200WithClientDebts() throws Exception {
        Debt d1 = buildValidDebt();
        d1.setClient(savedClient);
        d1.setDescription("Dívida A");
        Debt d2 = buildValidDebt();
        d2.setClient(savedClient);
        d2.setDescription("Dívida B");
        debtRepository.save(d1);
        debtRepository.save(d2);

        mockMvc.perform(get("/clients/{id}/debts", savedClient.getId()))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$", hasSize(2)));
    }

    @Test
    void getDebtById_returns200WithDebtJson() throws Exception {
        Debt debt = buildValidDebt();
        debt.setClient(savedClient);
        Debt saved = debtRepository.save(debt);

        mockMvc.perform(get("/debts/{id}", saved.getId()))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.id").value(saved.getId()))
                .andExpect(jsonPath("$.description").value("Conta de água"))
                .andExpect(jsonPath("$.amount").value(150.00));
    }

    @Test
    void getDebtById_whenNotFound_returns404() throws Exception {
        mockMvc.perform(get("/debts/{id}", 99999L))
                .andExpect(status().isNotFound());
    }

    @Test
    void patchDebt_marksPaid_returns200() throws Exception {
        Debt debt = buildValidDebt();
        debt.setClient(savedClient);
        Debt saved = debtRepository.save(debt);

        mockMvc.perform(patch("/debts/{id}", saved.getId()))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.status").value("PAID"));
    }

    @Test
    void patchDebt_nonExistent_returns404() throws Exception {
        mockMvc.perform(patch("/debts/{id}", 99999L))
                .andExpect(status().isNotFound());
    }

    @Test
    void deleteDebt_returns204() throws Exception {
        Debt debt = buildValidDebt();
        debt.setClient(savedClient);
        Debt saved = debtRepository.save(debt);

        mockMvc.perform(delete("/debts/{id}", saved.getId()))
                .andExpect(status().isNoContent());
    }

    @Test
    void deleteDebt_nonExistent_returns404() throws Exception {
        mockMvc.perform(delete("/debts/{id}", 99999L))
                .andExpect(status().isNotFound());
    }

    @Test
    void uploadPdf_withValidPdf_returns200AndSetsReceiptUrl() throws Exception {
        Debt debt = buildValidDebt();
        debt.setClient(savedClient);
        Debt saved = debtRepository.save(debt);

        byte[] pdfBytes = "%PDF-1.4 fake pdf content for test".getBytes();
        MockMultipartFile file = new MockMultipartFile(
                "file", "comprovante.pdf", "application/pdf", pdfBytes);

        mockMvc.perform(multipart("/debts/{id}/receipt", saved.getId()).file(file))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.receiptUrl").exists())
                .andExpect(jsonPath("$.receiptUrl", containsString("comprovante.pdf")));
    }

    @Test
    void uploadPdf_withEmptyFile_returns400() throws Exception {
        Debt debt = buildValidDebt();
        debt.setClient(savedClient);
        Debt saved = debtRepository.save(debt);

        MockMultipartFile emptyFile = new MockMultipartFile(
                "file", "empty.pdf", "application/pdf", new byte[0]);

        mockMvc.perform(multipart("/debts/{id}/receipt", saved.getId()).file(emptyFile))
                .andExpect(status().isBadRequest());
    }

    @Test
    void uploadPdf_withTextFile_returns400() throws Exception {
        Debt debt = buildValidDebt();
        debt.setClient(savedClient);
        Debt saved = debtRepository.save(debt);

        MockMultipartFile textFile = new MockMultipartFile(
                "file", "doc.txt", "text/plain", "plain text".getBytes());

        mockMvc.perform(multipart("/debts/{id}/receipt", saved.getId()).file(textFile))
                .andExpect(status().isBadRequest());
    }

    @Test
    void uploadPdf_withImageFile_returns400() throws Exception {
        Debt debt = buildValidDebt();
        debt.setClient(savedClient);
        Debt saved = debtRepository.save(debt);

        MockMultipartFile imageFile = new MockMultipartFile(
                "file", "img.png", "image/png", new byte[]{1, 2, 3});

        mockMvc.perform(multipart("/debts/{id}/receipt", saved.getId()).file(imageFile))
                .andExpect(status().isBadRequest());
    }

    @Test
    void downloadPdf_whenDebtHasReceipt_returns200WithPdfContentType() throws Exception {
        Path pdfFile = tempDir.resolve("test-receipt.pdf");
        byte[] pdfContent = "%PDF-1.4 test content".getBytes();
        Files.write(pdfFile, pdfContent);

        Debt debt = buildValidDebt();
        debt.setClient(savedClient);
        debt.setReceiptUrl(pdfFile.toAbsolutePath().toString());
        Debt saved = debtRepository.save(debt);

        mockMvc.perform(get("/debts/{id}/receipt", saved.getId()))
                .andExpect(status().isOk())
                .andExpect(header().string("Content-Type", containsString("application/pdf")));
    }

    @Test
    void downloadPdf_whenDebtHasNoReceipt_returns404() throws Exception {
        Debt debt = buildValidDebt();
        debt.setClient(savedClient);
        Debt saved = debtRepository.save(debt);

        mockMvc.perform(get("/debts/{id}/receipt", saved.getId()))
                .andExpect(status().isNotFound());
    }

    @Test
    void downloadPdf_whenDebtNotFound_returns404() throws Exception {
        mockMvc.perform(get("/debts/{id}/receipt", 99999L))
                .andExpect(status().isNotFound());
    }
}