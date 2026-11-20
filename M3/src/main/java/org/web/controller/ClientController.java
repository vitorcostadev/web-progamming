package org.web.controller;

import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.web.models.Client;
import org.web.repository.ClientRepository;

import java.util.List;

@RestController
@RequestMapping("/clients")
public class ClientController {
    private final ClientRepository repository;

    public ClientController(ClientRepository repository){
        this.repository = repository;
    }

    @PostMapping
    public ResponseEntity<Client> create(@Valid @RequestBody Client client){
        if(this.repository.existsById(client.getId())){
            return ResponseEntity.status(HttpStatus.CONFLICT).build();
        }

        if(client.getAddresses() != null){
            client.getAddresses().forEach(address -> address.setClient(client));
        }

        return ResponseEntity.status(HttpStatus.CREATED)
                .body(this.repository.save(client));
    }

    @GetMapping
    public ResponseEntity<List<Client>> listAll(){
        return ResponseEntity.ok(this.repository.findAll());
    }

    @GetMapping("/{clientId}")
    public ResponseEntity<Client> getClient(@PathVariable Long clientId) {
        return this.repository.findById(clientId)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }
}
