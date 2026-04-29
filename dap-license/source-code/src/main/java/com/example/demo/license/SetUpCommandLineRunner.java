package com.example.demo.license;

import java.io.File;

import javax.transaction.Transactional;

import org.springframework.beans.factory.InitializingBean;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.autoconfigure.AutoConfigureBefore;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

import com.example.demo.dao.License;
import com.example.demo.dao.LicenseRepository;

import lombok.extern.slf4j.Slf4j;

@Profile("custom")
@Component
@Slf4j
@AutoConfigureBefore(LicenseVerify.class)
public class SetUpCommandLineRunner implements InitializingBean{
    @Autowired
    private LicenseVerify licenseVerify;

    @Autowired
    private LicenseRepository licenseRepository;
    //@Value("${license.licensePath:config/license/license.lic}")
    private String licensePath="config/license/license.lic";


    @Transactional
    public void run() throws Exception {
        File licenseFile = new File(licensePath);
        if (!licenseFile.exists()) {
            // 查询数据记录
            License license = licenseRepository.findById(1L).orElse(null);
            ; // 取最新一条，可根据实际需求调整
            if (license != null && license.getBase64Code() != null) {
                // 如果有则将base64Code转换为文件保存到licensePath
                log.info("从数据库同步到本地文件");
                byte[] data = java.util.Base64.getDecoder().decode(license.getBase64Code());
                try (java.io.OutputStream out = new java.io.FileOutputStream(licenseFile)) {
                    out.write(data);
                }
                licenseVerify.installLicense();
            }
        }
        log.info("执行数据库同步成功");
    }


    @Override
    public void afterPropertiesSet() throws Exception {
       run();
    }

}
