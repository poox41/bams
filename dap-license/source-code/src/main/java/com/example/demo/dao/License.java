package com.example.demo.dao;

import java.util.Date;

import javax.persistence.Column;
import javax.persistence.Entity;
import javax.persistence.GeneratedValue;
import javax.persistence.GenerationType;
import javax.persistence.Id;
import javax.persistence.Table;

import lombok.Data;

@Entity
@Table(name = "license")
@Data
public class License {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String username;

    private String email;

    private String phone;

    private String company;

    private String productName="DAP";

    private String clusterCode;

     /**
     * 证书生效时间
     */
    private Date issuedTime = new Date();

    /**
     * 证书失效时间
     */
    private Date expiryTime;
    private Date createdTime;

    /**
     * 证书状态 待审批0  已生成1
     */
    private Integer status=0;
    
    @Column(columnDefinition = "LONGTEXT")
    private String base64Code;

    private String subject;

    private String description = "";
}
