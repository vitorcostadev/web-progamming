package org.web.controller;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;
import org.web.models.Client;
import org.web.repository.ClientRepository;

import static org.hamcrest.Matchers.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("test")
class ClientControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @Autowired
    private ObjectMapper objectMapper;

    @Autowired
    private ClientRepository clientRepository;

    @BeforeEach
    void setUp() {
        clientRepository.deleteAll();
    }

    // Builds a client WITHOUT addresses (for direct repo saves in test setup)
    private Client buildSimpleClient(String cpf, String email) {
        Client c = new Client();
        c.setName("João Silva");
        c.setCpf(cpf);
        c.setEmail(email);
        return c;
    }

    private String buildClientJson(String cpf, String email, String zipcode) throws Exception {
        return String.format("""
                {
                  "name": "João Silva",
                  "cpf": "%s",
                  "email": "%s",
                  "addresses": [{"zipcode": "%s", "houseNumber": "100"}]
                }""", cpf, email, zipcode);
    }

    @Test
    void postClient_withValidData_returns201AndPersistsRelationship() throws Exception {
        mockMvc.perform(post("/clients")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(buildClientJson("12345678901", "joao@email.com", "01310100")))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.id").exists())
                .andExpect(jsonPath("$.name").value("João Silva"))
                .andExpect(jsonPath("$.cpf").value("12345678901"))
                .andExpect(jsonPath("$.addresses", hasSize(1)))
                .andExpect(jsonPath("$.addresses[0].zipcode").value("01310100"));
    }

    @Test
    void postClient_withInvalidCpf_returns400() throws Exception {
        mockMvc.perform(post("/clients")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(buildClientJson("123", "joao@email.com", "01310100")))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.status").value(400));
    }

    @Test
    void postClient_withInvalidEmail_returns400() throws Exception {
        mockMvc.perform(post("/clients")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(buildClientJson("12345678901", "not-an-email", "01310100")))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.fields.email").exists());
    }

    @Test
    void postClient_withBlankName_returns400() throws Exception {
        String json = """
                {"name": "", "cpf": "12345678901", "email": "joao@email.com"}""";
        mockMvc.perform(post("/clients")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(json))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.fields.name").exists());
    }

    @Test
    void postClient_withInvalidZipcode_returns400() throws Exception {
        mockMvc.perform(post("/clients")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(buildClientJson("12345678901", "joao@email.com", "123")))
                .andExpect(status().isBadRequest());
    }

    @Test
    void postClient_withDuplicateCpf_returns409() throws Exception {
        // Persist first client directly (no addresses -> no cascade issue)
        clientRepository.save(buildSimpleClient("12345678901", "first@email.com"));

        mockMvc.perform(post("/clients")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(buildClientJson("12345678901", "other@email.com", "01310100")))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.status").value(409));
    }

    @Test
    void postClient_withDuplicateEmail_returns409() throws Exception {
        clientRepository.save(buildSimpleClient("12345678901", "shared@email.com"));

        mockMvc.perform(post("/clients")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(buildClientJson("98765432100", "shared@email.com", "01310100")))
                .andExpect(status().isConflict());
    }

    @Test
    void getClients_returns200WithList() throws Exception {
        clientRepository.save(buildSimpleClient("11111111111", "c1@email.com"));
        clientRepository.save(buildSimpleClient("22222222222", "c2@email.com"));

        mockMvc.perform(get("/clients"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$", hasSize(2)));
    }

    @Test
    void getClientById_whenExists_returns200() throws Exception {
        Client saved = clientRepository.save(buildSimpleClient("11111111111", "c1@email.com"));

        mockMvc.perform(get("/clients/{clientId}", saved.getId()))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.id").value(saved.getId()))
                .andExpect(jsonPath("$.name").value("João Silva"))
                .andExpect(jsonPath("$.cpf").value("11111111111"));
    }

    @Test
    void getClientById_whenNotFound_returns404() throws Exception {
        mockMvc.perform(get("/clients/{clientId}", 99999L))
                .andExpect(status().isNotFound());
    }
}