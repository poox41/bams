package com.example.demo.license.req;

import java.io.Serializable;

import org.springframework.web.multipart.MultipartFile;

import lombok.AllArgsConstructor;
import lombok.Data;

@Data
@AllArgsConstructor
public class LicenseAddReq implements Serializable{
    private static final long serialVersionUID = 1L;

    private String licenseBase64Code;

    // 覆盖掉原来的license
    private Boolean cover;

    private MultipartFile file;

}
