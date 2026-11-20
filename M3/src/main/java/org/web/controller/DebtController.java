package org.web.controller;

import jakarta.validation.Valid;
import org.springframework.core.io.Resource;
import org.springframework.core.io.UrlResource;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import org.web.models.Debt;
import org.web.models.DebtStatus;
import org.web.repository.ClientRepository;
import org.web.repository.DebtRepository;

import java.io.IOException;
import java.net.MalformedURLException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardCopyOption;
import java.util.List;
import java.util.Objects;
import java.util.UUID;

@RestController
public class DebtController {
    private final DebtRepository debtRepository;
    private final ClientRepository clientRepository;

    public DebtController(DebtRepository debtRepository, ClientRepository clientRepository) {
        this.debtRepository = debtRepository;
        this.clientRepository = clientRepository;
    }

    @PostMapping("/clients/{clientId}/debts")
    public ResponseEntity<Debt> create(@PathVariable Long clientId, @Valid @RequestBody Debt debt){
        return this.clientRepository.findById(clientId).map(client -> {
            debt.setClient(client);
            if (debt.getStatus() == null) {
                debt.setStatus(DebtStatus.PENDING);
            }
            return ResponseEntity.status(HttpStatus.CREATED)
                    .body(debtRepository.save(debt));
        }).orElse(ResponseEntity.notFound().build());
    }

    @GetMapping("/debts/{id}/receipt")
    public ResponseEntity<Resource> getReceipt(@PathVariable Long id) throws Exception {
        Debt debt = this.debtRepository.findById(id).orElse(null);

        if(debt == null) return ResponseEntity.notFound().build();

        Path filePath = Paths.get(debt.getReceiptUrl());
        Resource resource = new UrlResource(filePath.toUri());

        if (!resource.exists()) {
            return ResponseEntity.notFound().build();
        }

        return ResponseEntity.ok()
                .contentType(MediaType.APPLICATION_PDF)
                .header(HttpHeaders.CONTENT_DISPOSITION, "inline; filename=\"" + resource.getFilename() + "\"")
                .body(resource);
    }
    @PostMapping("/debts/{id}/receipt")
    public ResponseEntity<Debt> upload(@PathVariable Long id, @RequestParam("file")MultipartFile file){
        if(file.isEmpty() || !Objects.equals(file.getContentType(), "application/pdf")){
            return ResponseEntity.badRequest().build();
        }

        return this.debtRepository.findById(id).map(debt -> {
            try{
                Path uploadDir = Paths.get("uploads");
                if(!Files.exists(uploadDir)) Files.createDirectories(uploadDir);

                String filename = UUID.randomUUID() + "_" + file.getOriginalFilename();
                Path filePath = uploadDir.resolve(filename);
                Files.copy(file.getInputStream(), filePath, StandardCopyOption.REPLACE_EXISTING);

                debt.setReceiptUrl(filePath.toString());
                //debt.setStatus(DebtStatus.PAID);

                return ResponseEntity.ok(this.debtRepository.save(debt));
            } catch (IOException e) {
                return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).<Debt>build();
            }
        }).orElse(ResponseEntity.notFound().build());
    }

    @GetMapping("/clients/{clientId}/debts")
    public ResponseEntity<List<Debt>> listByClient(@PathVariable Long clientId){
        if (!this.clientRepository.existsById(clientId)) {
            return ResponseEntity.notFound().build();
        }
        return ResponseEntity.ok(this.debtRepository.findByClientId(clientId));
    }

    /**
     * Endpoint PATCH para realizar a alteração do status da dívida como PAID (se estiver em PENDING).
     * @param id O Id do cliente
     * @return 200 OK | 404 Not Found
     */
    @PatchMapping("/debts/{id}")
    public ResponseEntity<Debt> markPaid(@PathVariable Long id){
        return this.debtRepository.findById(id).map(debt -> {
            debt.setStatus(DebtStatus.PAID);
            return ResponseEntity.ok(this.debtRepository.save(debt));
        }).orElse(ResponseEntity.notFound().build());
    }

    /**
     * Endpoint DELETE para realizar a deleção de uma dívida cadastrada de um cliente.
     * @param id O id que representa divida
     * @return 204 No Content | 404 Not Found
     */
    @DeleteMapping("/debts/{id}")
    public ResponseEntity<Void> delete(@PathVariable Long id) {
        return this.debtRepository.findById(id).map(debt -> {
            this.debtRepository.delete(debt);
            return ResponseEntity.noContent().<Void>build();
        }).orElse(ResponseEntity.notFound().build());
    }

    @GetMapping("/debts/{id}")
    public ResponseEntity<Debt> getDebt(@PathVariable Long id){
        return this.debtRepository.findById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }
}
