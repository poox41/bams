/**
 * Project Name: true-license
 * File Name: LicenseVerify
 * Package Name: com.example.demo.licenseverify
 * Date: 2020/10/10 15:46
 * Author: hiven
 */
package com.example.demo.license;

import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.text.DateFormat;
import java.text.MessageFormat;
import java.text.SimpleDateFormat;
import java.util.HashMap;
import java.util.Map;
import java.util.prefs.Preferences;

import de.schlichtherle.license.CipherParam;
import de.schlichtherle.license.DefaultCipherParam;
import de.schlichtherle.license.DefaultLicenseParam;
import de.schlichtherle.license.KeyStoreParam;
import de.schlichtherle.license.LicenseContent;
import de.schlichtherle.license.LicenseContentException;
import de.schlichtherle.license.LicenseParam;
import lombok.extern.slf4j.Slf4j;


/**
 * @author hiven
 *         Lincense 校验、安装、卸载
 */
@Slf4j
public class LicenseVerify {
    /**
     * 证书subject
     */
    private final String subject;
    /**
     * 公钥别称
     */
    private final String publicAlias;
    /**
     * 访问公钥库的密码
     */
    private final String storePass;
    /**
     * 证书生成路径
     */
    private final String licensePath;
    /**
     * 密钥库存储路径
     */
    private final String publicKeysStorePath;
    /**
     * LicenseManager
     */
    private CustomLicenseManager licenseManager;
    /**
     * 证书是否安装成功标记
     */
    private boolean installSuccess;

    public LicenseVerify(String subject, String publicAlias, String storePass, String licensePath,
            String publicKeysStorePath) {
        this.subject = subject;
        this.publicAlias = publicAlias;
        this.storePass = storePass;
        this.licensePath = licensePath;
        this.publicKeysStorePath = publicKeysStorePath;
    }

    /**
     * <p>
     * 项目名称: true-license-demo
     * </p>
     * <p>
     * 文件名称: LicenseVerify.java
     * </p>
     * <p>
     * 方法描述: 安装 License 证书，读取证书相关的信息, 在 Bean 加入容器的时候自动调用
     * </p>
     * <p>
     * 创建时间: 2020/10/10 15:58
     * </p>
     *
     * @return void
     * @author hiven
     * @version 1.0
     */
    public void installLicense() {
        // 在此处做数据库文件同步

        LicenseContent licenseContent = null;
        DateFormat format = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss");
        try {
            Preferences preferences = Preferences.userNodeForPackage(LicenseVerify.class);

            CipherParam cipherParam = new DefaultCipherParam(storePass);

            KeyStoreParam publicStoreParam = new CustomKeyStoreParam(LicenseVerify.class,
                    publicKeysStorePath,
                    publicAlias,
                    storePass,
                    null);
            LicenseParam licenseParam = new DefaultLicenseParam(subject, preferences, publicStoreParam, cipherParam);

            licenseManager = new CustomLicenseManager(licenseParam);
            licenseManager.uninstall();
            File licenseFile = new File(licensePath);
            if (!licenseFile.exists()) {
                throw new RuntimeException("系统未获得授权");
            }
            licenseContent = licenseManager.install(licenseFile);

            installSuccess = true;
            log.info("------------------------------- 证书安装成功 -------------------------------");
            log.info(MessageFormat.format("证书校验通过，License有效期：{0} - {1}", format.format(licenseContent.getNotBefore()),
                    format.format(licenseContent.getNotAfter())));
        } catch (Exception e) {
            installSuccess = false;
            log.error("------------------------------- 证书安装失败 -------------------------------");

            log.error(e.getMessage(), e);
        }
    }

    /**
     * <p>
     * 项目名称: true-license-demo
     * </p>
     * <p>
     * 文件名称: LicenseVerify.java
     * </p>
     * <p>
     * 方法描述: 卸载证书，在 Bean 从容器移除的时候自动调用
     * </p>
     * <p>
     * 创建时间: 2020/10/10 15:58
     * </p>
     *
     * @return void
     * @author hiven
     * @version 1.0
     */
    public void unInstallLicense() {
        if (installSuccess) {
            try {
                licenseManager.uninstall();
                log.info("------------------------------- 证书卸载成功 -------------------------------");
            } catch (Exception e) {
                log.error("------------------------------- 证书卸载失败 -------------------------------");
                log.error(e.getMessage(), e);
            }
        }
    }

    /**
     * <p>
     * 项目名称: true-license-demo
     * </p>
     * <p>
     * 文件名称: LicenseVerify.java
     * </p>
     * <p>
     * 方法描述:
     * </p>
     * <p>
     * 创建时间: 2020/10/10 16:00
     * </p>
     *
     * @return boolean
     * @author hiven
     * @version 1.0
     */
    public Map<String, Object> verify() {
        DateFormat format = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss");
        Boolean status = false;
        String msg = "";
        File licenseFile = new File(licensePath);
        if (!licenseFile.exists()) {
            throw new RuntimeException("系统未获得授权");
        }
        LicenseContent licenseContent = getLicenseContent();
        try {
            licenseContent = licenseManager.verify();
            status = true;
            msg = MessageFormat.format("License有效期：{0} - {1}", format.format(licenseContent.getNotBefore()),
                    format.format(licenseContent.getNotAfter()));
        } catch (LicenseContentException e) {
            log.error("证书License失败" + e.getMessage(), e);
            msg = e.getMessage();
        } catch (Exception e) {
            log.error("证书License失败" + e.getMessage(), e);
            msg = e.getMessage();
        }
        log.info(msg);
        Map<String, Object> result = new HashMap<String, Object>();
        result.put("status", status);
        result.put("msg", msg);
        licenseContent.setHolder(null);
        licenseContent.setIssuer(null);
        result.put("content", licenseContent);
        return result;
    }

    public LicenseContent getLicenseContent() {
        LicenseContent licenseContent = null;

        try {

            licenseContent = licenseManager.getLicenseContent(loadLicenseKey(new File(licensePath)));
        } catch (IOException e) {
            // TODO Auto-generated catch block
            e.printStackTrace();
        } catch (Exception e) {
            // TODO Auto-generated catch block
            e.printStackTrace();
        }
        return licenseContent;
    }

    protected static byte[] loadLicenseKey(final File keyFile)
            throws IOException {
        // Allow max 1MB size files and let the verifier detect a partial read
        final int size = Math.min((int) keyFile.length(), 1024 * 1024);
        final byte[] b = new byte[size];
        final InputStream in = new FileInputStream(keyFile);
        try {
            // Let the verifier detect a partial read as an error
            in.read(b);
        } finally {
            in.close();
        }
        return b;
    }
}
