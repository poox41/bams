/**
 * Project Name: true-license
 * File Name: LicenseCreatorController
 * Package Name: com.example.demo.controller
 * Date: 2020/10/10 13:36
 * Author: hiven
 */
package com.example.demo.controller;

import javax.servlet.http.HttpServletResponse;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Profile;
import org.springframework.data.domain.Page;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.example.demo.dao.License;
import com.example.demo.license.LicenseCreatorParam;
import com.example.demo.service.LicenseCreatorService;

/**
 * @author hiven
 */
@Profile("prod")
@RestController
@RequestMapping("/license")
public class LicenseCreatorManageController {
    @Autowired
    private LicenseCreatorService licenseCreatorService;

    @Value("${license.licensePath:config/license/license.lic}")
    private String licensePath;

    /**
     * <p>
     * 项目名称: true-license-demo
     * </p>
     * <p>
     * 文件名称: LicenseCreatorController.java
     * </p>
     * <p>
     * 方法描述: 生成证书
     * </p>
     * <p>
     * 创建时间: 2020/10/10 13:42
     * </p>
     *
     * @param param 证书创建参数
     * @return java.util.Map<java.lang.String, java.lang.Object>
     * @author hiven
     * @version 1.0
     */

    @PostMapping("")
    public License createLicense(@RequestBody LicenseCreatorParam param, HttpServletResponse response) {
        return licenseCreatorService.save(param);
        // Map result = licenseCreatorService.generateLicense(param);
        // String tmpLicensePath = (String) result.get("tmpLicensePath");
        // if ("base64".equals(param.getKind())) {
        // // 将licensePath的文件转base64
        // String fileBase64Code = "";
        // try (InputStream in = new FileInputStream(tmpLicensePath)) {
        // byte[] fileBytes = toByteArray(in);
        // fileBase64Code = Base64.getEncoder().encodeToString(fileBytes);
        // } catch (Exception e) {
        // // 处理异常
        // result.put("error", "读取或编码文件失败: " + e.getMessage());
        // return result;
        // }
        // result.put("base64", fileBase64Code);
        // // 将result 以json格式返回（此处直接return result即可，Spring会自动转json）
        // return result;
        // } else {
        // // 直接将licensePath的文件返回文件流
        // try {
        // File file = new File(tmpLicensePath);
        // InputStreamResource resource = new InputStreamResource(new
        // FileInputStream(file));
        // return ResponseEntity.ok()
        // .header("Content-Disposition", "attachment; filename=license.lic")
        // .contentLength(file.length())
        // .contentType(MediaType.APPLICATION_OCTET_STREAM)
        // .body(resource);
        // } catch (Exception e) {
        // // 处理异常
        // result.put("error", "文件下载失败: " + e.getMessage());
        // return result;
        // }
        // }
    }

    @GetMapping("/{id}")
    public License getLicenseById(@PathVariable Long id) {
        return licenseCreatorService.getLicenseById(id);
    }

    @GetMapping("/page")
    public Page<License> licensePage(@RequestParam(defaultValue = "0") Integer page,
            @RequestParam(defaultValue = "10") Integer size,
            @RequestParam(required = false) Integer status) {
        page = page > 0 ? page - 1 : page;
        return licenseCreatorService.licensePage(page, size, status);
    }

    @PatchMapping("/{id}")
    public License updatLicenseStatus(@PathVariable Long id, @RequestParam(defaultValue = "1") Integer status) {
        return licenseCreatorService.updatLicenseStatus(id, status);
    }

}
