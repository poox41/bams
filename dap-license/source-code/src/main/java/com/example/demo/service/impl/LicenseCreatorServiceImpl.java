/**
 * Project Name: true-license
 * File Name: LicenseCreatorServiceImpl
 * Package Name: com.example.demo.service.impl
 * Date: 2020/10/10 13:44
 * Author: hiven
 */
package com.example.demo.service.impl;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.text.SimpleDateFormat;
import java.util.Base64;
import java.util.Date;
import java.util.HashMap;
import java.util.Map;
import java.util.Optional;

import javax.mail.internet.MimeMessage;
import javax.transaction.Transactional;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.mail.javamail.JavaMailSender;
import org.springframework.mail.javamail.MimeMessageHelper;
import org.springframework.scheduling.concurrent.ThreadPoolTaskExecutor;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;

import com.example.demo.dao.License;
import com.example.demo.dao.LicenseRepository;
import com.example.demo.license.LicenseCreator;
import com.example.demo.license.LicenseCreatorParam;
import com.example.demo.license.LicenseVerify;
import com.example.demo.license.req.LicenseAddReq;
import com.example.demo.service.LicenseCreatorService;

import de.schlichtherle.license.LicenseContent;
import lombok.extern.slf4j.Slf4j;

/**
 * @author hiven
 */
@Service
@Slf4j
public class LicenseCreatorServiceImpl implements LicenseCreatorService {
    @Autowired
    private LicenseVerify licenseVerify;
    @Value("${license.licensePath:config/license/license.lic}")
    private String licensePath;

    @Value("${license.licenseTmpDir:config/license/tmp}")
    private String licenseTmpDir;

    @Value("${spring.mail.username}")
    private String fromEmail;

    @Autowired
    private LicenseRepository licenseRepository;

    @Autowired
    private JavaMailSender mailSender;

    @Autowired
    private ThreadPoolTaskExecutor threadPoolTaskExecutor;

    @SuppressWarnings("unchecked")
    @Override
    @Transactional
    public Map<String, Object> addLicense(LicenseAddReq licenseAddReq) {
        String base64code = null;
        if (licenseAddReq.getFile() != null && !licenseAddReq.getFile().isEmpty()) {
            // 文件不为空，写入到licensePath，并转为base64
            try (InputStream in = licenseAddReq.getFile().getInputStream();
                    OutputStream out = new FileOutputStream(licensePath)) {
                byte[] buffer = new byte[4096];
                int len;
                ByteArrayOutputStream baos = new ByteArrayOutputStream();
                while ((len = in.read(buffer)) != -1) {
                    out.write(buffer, 0, len);
                    baos.write(buffer, 0, len);
                }
                base64code = Base64.getEncoder().encodeToString(baos.toByteArray());
            } catch (Exception e) {
                e.printStackTrace();
            }
        } else if (!StringUtils.isEmpty(licenseAddReq.getLicenseBase64Code())) {
            // 文件为空，base64转文件
            base64code = licenseAddReq.getLicenseBase64Code();
            if (base64code != null) {
                base64code = base64code.replaceAll("\\s+", "");
            }
            byte[] data = Base64.getDecoder().decode(base64code);
            try (OutputStream out = new FileOutputStream(licensePath)) {
                out.write(data);
            } catch (Exception e) {
                e.printStackTrace();
            }
        } else {
            throw new RuntimeException("license信息为空");
        }
        // 保存数据库
        License license = licenseRepository.findById(1L).orElse(null);
        if (license == null) {
            license = new License();
        }
        license.setBase64Code(base64code);
        licenseRepository.save(license);
        Map<String, Object> map = new HashMap<>();
        LicenseContent licenseContent = licenseVerify.getLicenseContent();
        map.put("status", true);
        licenseContent.setHolder(null);
        licenseContent.setIssuer(null);
        map.put("content", licenseContent);
        return map;

    }

    /**
     * <p>
     * 项目名称: true-license-demo
     * </p>
     * <p>
     * 文件名称: LicenseCreatorServiceImpl.java
     * </p>
     * <p>
     * 方法描述: 生成证书
     * </p>
     * <p>
     * 创建时间: 2020/10/10 13:46
     * </p>
     *
     * @param param 证书创建参数
     * @return java.util.Map<java.lang.String, java.lang.Object>
     * @author hiven
     * @version 1.0
     */
    @Override
    public Map<String, Object> generateLicense(LicenseCreatorParam param) {
        Map<String, Object> resultMap = new HashMap<>(3);
        // 判断licenseTmpDir路径是否存在 不存在则创建
        File tmpDir = new File(licenseTmpDir);
        if (!tmpDir.exists()) {
            tmpDir.mkdirs();
        }
        // 使用uuid生成证书的文件名
        String uuid = java.util.UUID.randomUUID().toString().replace("-", "");
        String tmpLicensePath = licenseTmpDir + File.separator + uuid + ".lic";

        param.setLicensePath(tmpLicensePath);
        LicenseCreator licenseCreator = new LicenseCreator(param);
        boolean result = licenseCreator.generateLicense();

        if (result) {
            resultMap.put("result", "ok");
            resultMap.put("tmpLicensePath", param.getLicensePath());
            resultMap.put("msg", param);

        } else {
            resultMap.put("result", "error");
            resultMap.put("msg", "证书文件生成失败！");
        }

        return resultMap;
    }

    @Transactional
    @Override
    public License updatLicenseStatus(Long id, Integer status) {
        LicenseCreatorParam saveLicense = new LicenseCreatorParam();
        Optional<License> licenseOp = licenseRepository.findById(id);
        if (!licenseOp.isPresent()) {
            throw new RuntimeException("无法获取License信息");
        }
        License param = licenseOp.get();
        saveLicense.setCompany(param.getCompany());
        saveLicense.setUsername(param.getUsername());
        saveLicense.setEmail(param.getEmail());
        saveLicense.setPhone(param.getPhone());
        saveLicense.setProductName(param.getProductName());
        saveLicense.setClusterCode(param.getClusterCode());
        saveLicense.setIssuedTime(param.getIssuedTime());
        saveLicense.setExpiryTime(param.getExpiryTime());
        saveLicense.setSubject(param.getSubject());
        saveLicense.setDescription(param.getDescription());
        Map result = this.generateLicense(saveLicense);
        String tmpLicensePath = (String) result.get("tmpLicensePath");
        // 将licensePath的文件转base64
        String fileBase64Code = "";
        try (InputStream in = new FileInputStream(tmpLicensePath)) {
            byte[] fileBytes = toByteArray(in);
            fileBase64Code = Base64.getEncoder().encodeToString(fileBytes);
        } catch (Exception e) {
            String errString = "读取或编码文件失败: " + e.getMessage();
            throw new RuntimeException(errString);
        }
        licenseRepository.updatLicenseBaseCode(id, fileBase64Code);
        licenseRepository.updatLicenseStatus(id, status);
        param.setBase64Code(fileBase64Code);
        param.setStatus(status);

        if (StringUtils.hasText(param.getEmail())) {
            // 使用线程池异步发送
            // 发送HTML格式邮件
            threadPoolTaskExecutor.execute(() -> {
                log.info("异步执行 发送证书生成成功邮件");
                try {
                    this.sendLicenseSuccessEmail(param.getEmail(), param);
                } catch (Exception e) {
                    log.error("发送证书生成成功邮件失败", e);
                }
            });
        }
        return param;
    }

    @Override
    public License getLicenseById(Long id) {
        return licenseRepository.findById(id).orElse(null);
    }

    @Override
    public Page<License> licensePage(Integer page, Integer size, Integer status) {
        Pageable pageParm = PageRequest.of(page, size);
        return licenseRepository.page(status, pageParm);
    }

    @Override
    public License save(LicenseCreatorParam param) {
        License saveLicense = new License();
        saveLicense.setCompany(param.getCompany());
        saveLicense.setUsername(param.getUsername());
        saveLicense.setEmail(param.getEmail());
        saveLicense.setPhone(param.getPhone());
        saveLicense.setProductName(param.getProductName());
        saveLicense.setClusterCode(param.getClusterCode());
        saveLicense.setIssuedTime(param.getIssuedTime());
        saveLicense.setExpiryTime(param.getExpiryTime());
        saveLicense.setCreatedTime(new Date());
        saveLicense.setStatus(0);
        saveLicense.setSubject(param.getSubject());
        saveLicense.setDescription(param.getDescription());
        return licenseRepository.save(saveLicense);
    }

    // 工具方法
    private byte[] toByteArray(InputStream in) throws IOException {
        ByteArrayOutputStream buffer = new ByteArrayOutputStream();
        int nRead;
        byte[] data = new byte[4096];
        while ((nRead = in.read(data, 0, data.length)) != -1) {
            buffer.write(data, 0, nRead);
        }
        return buffer.toByteArray();
    }

    /**
     * 发送HTML格式的证书生成成功邮件
     */
    private void sendLicenseSuccessEmail(String to, License param) {
        try {
            MimeMessage message = mailSender.createMimeMessage();
            MimeMessageHelper helper = new MimeMessageHelper(message, true, "UTF-8");
            helper.setFrom(fromEmail);
            helper.setTo(to);
            helper.setSubject("证书生成成功通知");

            // 读取HTML模板并替换占位符
            String htmlContent = buildLicenseSuccessHtmlFromTemplate(param);
            helper.setText(htmlContent, true);

            mailSender.send(message);
            log.info("邮件发送成功，收件人: {}", to);
        } catch (Exception e) {
            log.error("邮件发送失败，收件人: {}", to, e);
        }
    }

    /**
     * 从模板文件构建证书生成成功的HTML邮件内容
     */
    private String buildLicenseSuccessHtmlFromTemplate(License param) {
        try {
            // 读取模板文件
            String htmlTemplate = readFileContent("emailContent.html");
            String issuedString = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss").format(param.getIssuedTime());
            String expiryString = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss").format(param.getExpiryTime());
            // 替换占位符
            String htmlContent = htmlTemplate
                    .replace("{{ productname }}", param.getProductName() != null ? param.getProductName() : "DAP")
                    .replace("{{ companyname }}", param.getCompany() != null ? param.getCompany() : "")
                    .replace("{{ dateRange }}", String.format("%s - %s", issuedString, expiryString))
                    .replace("{{ base64code }}", param.getBase64Code() != null ? param.getBase64Code() : "");

            return htmlContent;
        } catch (Exception e) {
            log.error("读取邮件模板失败", e);
            // 如果模板读取失败，返回简单的HTML内容
            return buildSimpleHtmlContent(param);
        }
    }

    /**
     * 读取文件内容
     */
    private String readFileContent(String fileName) throws IOException {
        try (InputStream inputStream = getClass().getClassLoader().getResourceAsStream(fileName);
                java.io.BufferedReader reader = new java.io.BufferedReader(
                        new java.io.InputStreamReader(inputStream, "UTF-8"))) {
            StringBuilder content = new StringBuilder();
            String line;
            while ((line = reader.readLine()) != null) {
                content.append(line).append("\n");
            }
            return content.toString();
        }
    }

    /**
     * 构建简单的HTML内容（备用方案）
     */
    private String buildSimpleHtmlContent(License param) {
        StringBuilder html = new StringBuilder();
        html.append("<!DOCTYPE html>");
        html.append("<html>");
        html.append("<head>");
        html.append("<meta charset='UTF-8'>");
        html.append("<title>证书生成成功</title>");
        html.append("<style>");
        html.append("body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }");
        html.append(".container { max-width: 600px; margin: 0 auto; padding: 20px; }");
        html.append(".header { background-color: #4CAF50; color: white; padding: 20px; text-align: center; }");
        html.append(".content { padding: 20px; background-color: #f9f9f9; }");
        html.append(".info { margin: 10px 0; }");
        html.append(".label { font-weight: bold; color: #555; }");
        html.append(".footer { text-align: center; padding: 20px; color: #666; font-size: 12px; }");
        html.append("</style>");
        html.append("</head>");
        html.append("<body>");
        html.append("<div class='container'>");
        html.append("<div class='header'>");
        html.append("<h1>证书生成成功</h1>");
        html.append("</div>");
        html.append("<div class='content'>");
        html.append("<p>您好！您的证书已成功生成，详细信息如下：</p>");
        html.append("<div class='info'><span class='label'>产品名称：</span>"
                + (param.getProductName() != null ? param.getProductName() : "DAP") + "</div>");
        html.append("<div class='info'><span class='label'>证书主题：</span>"
                + (param.getSubject() != null ? param.getSubject() : "") + "</div>");
        html.append("<div class='info'><span class='label'>生效时间：</span>" + (param.getIssuedTime() != null
                ? new SimpleDateFormat("yyyy-MM-dd HH:mm:ss").format(param.getIssuedTime())
                : "") + "</div>");
        html.append("<div class='info'><span class='label'>失效时间：</span>" + (param.getExpiryTime() != null
                ? new SimpleDateFormat("yyyy-MM-dd HH:mm:ss").format(param.getExpiryTime())
                : "") + "</div>");
        if (param.getDescription() != null && !param.getDescription().isEmpty()) {
            html.append("<div class='info'><span class='label'>描述：</span>" + param.getDescription() + "</div>");
        }
        html.append("<p>请妥善保管您的证书信息，如有问题请联系管理员。</p>");
        html.append("</div>");
        html.append("<div class='footer'>");
        html.append("<p>此邮件由系统自动发送，请勿回复。</p>");
        html.append("</div>");
        html.append("</div>");
        html.append("</body>");
        html.append("</html>");

        return html.toString();
    }
}
