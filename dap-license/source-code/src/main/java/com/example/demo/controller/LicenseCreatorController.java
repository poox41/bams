/**
 * Project Name: true-license
 * File Name: LicenseCreatorController
 * Package Name: com.example.demo.controller
 * Date: 2020/10/10 13:36
 * Author: hiven
 */
package com.example.demo.controller;

import java.util.HashMap;
import java.util.Map;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Profile;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

import com.example.demo.license.LicenseVerify;
import com.example.demo.license.req.LicenseAddReq;
import com.example.demo.service.LicenseCreatorService;
import com.example.demo.util.ClusterUtil;

/**
 * @author hiven
 */
@Profile("custom")
@RestController
@RequestMapping("/license")
public class LicenseCreatorController {
    @Autowired
    private LicenseCreatorService licenseCreatorService;
    private LicenseVerify licenseVerify;

    @Value("${license.licensePath:config/license/license.lic}")
    private String licensePath;

    @Autowired
    public void setLicenseVerify(LicenseVerify licenseVerify) {
        this.licenseVerify = licenseVerify;
    }

    @GetMapping("/check")
    public Map<String, Object> checkLicense() {
        Map result = new HashMap<>();
        try {
            result = licenseVerify.verify();
        } catch (Exception e) {
            result.put("msg", e.getMessage());
            result.put("status", false);
        }
        String clusterCode = ClusterUtil.getClusterCode();
        String k8sVersion = ClusterUtil.getK8SVersion();
        result.put("k8sVersion", k8sVersion);
        result.put("clusterCode", clusterCode);
        return result;
    }

    /*
     * 增加license
     */

    @PostMapping("/import")
    public Map<String, Object> addLicense(
            @RequestParam(value = "file", required = false) MultipartFile file,
            @RequestParam(value = "licenseBase64Code", required = false) String licenseBase64Code,
            @RequestParam(value = "cover", defaultValue = "true") Boolean cover) {
        LicenseAddReq req = new LicenseAddReq(licenseBase64Code, cover, file);
        return licenseCreatorService.addLicense(req);
    }

}
