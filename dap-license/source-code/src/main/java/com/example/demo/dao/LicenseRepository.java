package com.example.demo.dao;

import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;


public interface LicenseRepository extends JpaRepository<License, Long> {

    @Query("select l from License l where (:status is null or l.status = :status) order by l.createdTime desc")
    Page<License> page(Integer status, Pageable pageable);

    @Modifying
    @Query("update License l set l.status = :status where l.id = :id")    
    Integer updatLicenseStatus(Long id ,Integer status);

    @Modifying
    @Query("update License l set l.base64Code = :baseCode where l.id = :id")    
    Integer updatLicenseBaseCode(Long id ,String baseCode);
}

