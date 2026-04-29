/**
 * Project Name: true-license
 * File Name: CustomLicenseManager
 * Package Name: com.example.demo.entity
 * Date: 2020/10/10 13:02
 * Author: hiven
 */
package com.example.demo.license;

import java.beans.XMLDecoder;
import java.io.BufferedInputStream;
import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.UnsupportedEncodingException;
import java.util.Date;
import java.util.Map;

import com.example.demo.util.ClusterUtil;

import de.schlichtherle.license.LicenseContent;
import de.schlichtherle.license.LicenseContentException;
import de.schlichtherle.license.LicenseManager;
import de.schlichtherle.license.LicenseNotary;
import de.schlichtherle.license.LicenseParam;
import de.schlichtherle.license.NoLicenseInstalledException;
import de.schlichtherle.xml.GenericCertificate;
import lombok.extern.slf4j.Slf4j;

/**
 * @author hiven
 * 自定义 License 管理，创建、安装、校验等
 */
@Slf4j
public class CustomLicenseManager extends LicenseManager {
    /**
     * XML 编码
     */
    private static final String XML_CHARSET = "UTF-8";
    /**
     * 默认 BUFSIZE
     */
    private static final int DEFAULT_BUFSIZE = 8 * 1024;

    public CustomLicenseManager(LicenseParam param) {
        super(param);
    }

    /**
     * <p>项目名称: true-license-demo </p>
     * <p>文件名称: CustomLicenseManager.java </p>
     * <p>方法描述: 重写 License 创建 </p>
     * <p>创建时间: 2020/10/10 13:11 </p>
     *
     * @param content LicenseContent
     * @param notary  LicenseNotary
     * @return byte[]
     * @author hiven
     * @version 1.0
     */
    @Override
    protected synchronized byte[] create(LicenseContent content, LicenseNotary notary) throws Exception {
        initialize(content);
        this.validateCreate(content);
        final GenericCertificate certificate = notary.sign(content);
        return getPrivacyGuard().cert2key(certificate);
    }

    /**
     * <p>项目名称: true-license-demo </p>
     * <p>文件名称: CustomLicenseManager.java </p>
     * <p>方法描述: 重写 License 安装 </p>
     * <p>创建时间: 2020/10/10 13:13 </p>
     *
     * @param key    key
     * @param notary LicenseNotary
     * @return de.schlichtherle.license.LicenseContent
     * @author hiven
     * @version 1.0
     */
    @Override
    protected synchronized LicenseContent install(final byte[] key, final LicenseNotary notary) throws Exception {
        final GenericCertificate certificate = getPrivacyGuard().key2cert(key);

        notary.verify(certificate);
        final LicenseContent content = (LicenseContent) this.load(certificate.getEncoded());
        this.validate(content);
        setLicenseKey(key);
        setCertificate(certificate);

        return content;
    }
 protected synchronized LicenseContent getLicenseContent(final byte[] key) throws Exception {
        LicenseNotary notary = getLicenseNotary();
        final GenericCertificate certificate = getPrivacyGuard().key2cert(key);
        notary.verify(certificate);
        final LicenseContent content = (LicenseContent) this.load(certificate.getEncoded());
        return content;
    }

    /**
     * <p>项目名称: true-license-demo </p>
     * <p>文件名称: CustomLicenseManager.java </p>
     * <p>方法描述: 重写 License 校验 </p>
     * <p>创建时间: 2020/10/10 13:14 </p>
     *
     * @param notary LicenseNotary
     * @return de.schlichtherle.license.LicenseContent
     * @author hiven
     * @version 1.0
     */
    @Override
    protected synchronized LicenseContent verify(final LicenseNotary notary) throws Exception {
        GenericCertificate certificate;

        // Load license key from preferences,
         File licenseFile = new File("config/license/license.lic");
            if (!licenseFile.exists()) {
                throw new RuntimeException("系统未获得授权");
            }
        final byte[] key = loadLicenseKey(licenseFile);
        if (null == key) {
            throw new NoLicenseInstalledException(getLicenseParam().getSubject());
        }

        certificate = getPrivacyGuard().key2cert(key);
        notary.verify(certificate);
        final LicenseContent content = (LicenseContent) this.load(certificate.getEncoded());
        this.validate(content);
        setCertificate(certificate);

        return content;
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

    /**
     * <p>项目名称: true-license-demo </p>
     * <p>文件名称: CustomLicenseManager.java </p>
     * <p>方法描述: 校验生成证书的参数信息 </p>
     * <p>创建时间: 2020/10/10 13:14 </p>
     *
     * @param content LicenseContent
     * @return void
     * @author hiven
     * @version 1.0
     */
    protected synchronized void validateCreate(final LicenseContent content) throws LicenseContentException {
        final Date now = new Date();
        final Date notBefore = content.getNotBefore();
        final Date notAfter = content.getNotAfter();
        if (null != notAfter && now.after(notAfter)) {
            throw new LicenseContentException("证书失效时间不能早于当前时间");
        }
        if (null != notBefore && null != notAfter && notAfter.before(notBefore)) {
            throw new LicenseContentException("证书生效时间不能晚于证书失效时间");
        }
        final String consumerType = content.getConsumerType();
        if (null == consumerType) {
            throw new LicenseContentException("用户类型不能为空");
        }
    }

    /**
     * <p>项目名称: true-license-demo </p>
     * <p>文件名称: CustomLicenseManager.java </p>
     * <p>方法描述: 重写 License 验证 </p>
     * <p>创建时间: 2020/10/10 13:15 </p>
     *
     * @param content LicenseContent
     * @return void
     * @author hiven
     * @version 1.0
     */
    @Override
    protected synchronized void validate(final LicenseContent content) throws LicenseContentException {
       
        //super.validate(content);
        
         final Date now = new Date();
        final Date notBefore = content.getNotBefore();
        if (null != notBefore && now.before(notBefore))
            throw new LicenseContentException("License还不可以使用，未到使用时间");
        final Date notAfter = content.getNotAfter();
        if (null != notAfter && now.after(notAfter))
            throw new LicenseContentException("License已失效");
        
        // 判断集群id是否匹配
        Object extra = content.getExtra(); 
        if(extra != null && extra instanceof Map){
            Map<String,Object> extraData = (Map<String,Object>)extra;
            String clusterCode = (String)extraData.get("clusterCode");
            // 获取集群的clusterCode
            String realClusterCode = ClusterUtil.getClusterCode();
            if (realClusterCode==null || realClusterCode.isEmpty()) {
                 throw new LicenseContentException("License服务器无法获取集群Code请联系管理员");
            }
            if (!realClusterCode.equals(clusterCode)) {
                throw new LicenseContentException("License与当前集群不匹配，请重新获取授权");
            }
        }else{
            throw new LicenseContentException("License与当前集群不匹配，请重新获取授权");
        }  
    }

    /**
     * <p>项目名称: true-license-demo </p>
     * <p>文件名称: CustomLicenseManager.java </p>
     * <p>方法描述: XMLDecoder 解析 XML </p>
     * <p>创建时间: 2020/10/10 13:16 </p>
     *
     * @param encoded encoded
     * @return java.lang.Object
     * @author hiven
     * @version 1.0
     */
    private Object load(String encoded) {
        BufferedInputStream inputStream = null;
        XMLDecoder decoder = null;
        try {
            inputStream = new BufferedInputStream(new ByteArrayInputStream(encoded.getBytes(XML_CHARSET)));

            decoder = new XMLDecoder(new BufferedInputStream(inputStream, DEFAULT_BUFSIZE), null, null);

            return decoder.readObject();
        } catch (UnsupportedEncodingException e) {
            e.printStackTrace();
        } finally {
            try {
                if (decoder != null) {
                    decoder.close();
                }
                if (inputStream != null) {
                    inputStream.close();
                }
            } catch (Exception e) {
                log.error("XMLDecoder解析XML失败", e);
            }
        }
        return null;
    }

    /**
     * <p>项目名称: true-license-demo </p>
     * <p>文件名称: CustomLicenseManager.java </p>
     * <p>方法描述: 获取当前服务器需要额外校验的 License 参数 </p>
     * <p>创建时间: 2020/10/10 13:16 </p>
     *
     * @return com.example.demo.license.LicenseCheckModel
     * @author hiven
     * @version 1.0
     */
    private LicenseCheckModel getServerInfos() {
        //操作系统类型
        String osName = System.getProperty("os.name").toLowerCase();
        AbstractServerInfos abstractServerInfos;

        //根据不同操作系统类型选择不同的数据获取方法
        if (osName.startsWith("windows")) {
            abstractServerInfos = new WindowsServerInfos();
        } else if (osName.startsWith("linux")) {
            abstractServerInfos = new LinuxServerInfos();
        } else {//其他服务器类型
            abstractServerInfos = new LinuxServerInfos();
        }

        return abstractServerInfos.getServerInfos();
    }

 
}
