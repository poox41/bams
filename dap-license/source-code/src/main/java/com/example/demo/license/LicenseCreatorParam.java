/**
 * Project Name: true-license
 * File Name: LicenseCreatorParam
 * Package Name: com.example.demo.entity
 * Date: 2020/10/10 10:49
 * Author: hiven
 */
package com.example.demo.license;

import java.io.Serializable;
import java.util.Date;

import com.fasterxml.jackson.annotation.JsonFormat;

import lombok.Data;

/**
 * @author hiven
 * License 创建参数
 */
@Data
public class LicenseCreatorParam implements Serializable {
    private static final long serialVersionUID = 1L;

    /**
     * 证书 subject
     */
    private String subject;

     private String username;

    private String email;

    private String phone;

    private String company;

    private String productName="DAP";

    /**
     * 密钥（私钥）别称
     */
    private String privateAlias="privateKey";

    /**
     * 密钥（私钥）密码（需要妥善保管，不能让使用者知道）
     */
    private String keyPass="priwd123456";

    /**
     * 访问秘钥库（私钥）的密码
     */
    private String storePass="pubwd123456";

    /**
     * 证书生成路径
     */
    private String licensePath = "config/license/license.lic";

    /**
     * 密钥（私钥）库存储路径
     */
    private String privateKeysStorePath="config/license/privateKeys.keystore";

    /**
     * 证书生效时间
     */
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private Date issuedTime = new Date();

    /**
     * 证书失效时间
     */
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private Date expiryTime;

    /**
     * 用户类型
     */
    private String consumerType = "user";

    /**
     * 用户数量
     */
    private Integer consumerAmount = 1;

    /**
     * 描述信息
     */
    private String description = "";

    /*
     * base64 or file
     */
    private String kind = "base64";

    private String clusterCode;
}
