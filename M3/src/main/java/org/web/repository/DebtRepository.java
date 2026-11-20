package org.web.repository;

import org.springframework.data.jpa.repository.JpaRepository;
import org.web.models.Debt;

import java.util.List;

public interface DebtRepository extends JpaRepository<Debt, Long> {
    List<Debt> findByClientId(Long id);
}
