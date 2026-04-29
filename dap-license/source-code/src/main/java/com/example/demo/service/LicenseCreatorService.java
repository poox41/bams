/**
 * Project Name: true-license
 * File Name: LicenseCreatorService
 * Package Name: com.example.demo.service
 * Date: 2020/10/10 13:44
 * Author: hiven
 */
package com.example.demo.service;

import java.util.Map;

import org.springframework.data.domain.Page;

import com.example.demo.dao.License;
import com.example.demo.license.LicenseCreatorParam;
import com.example.demo.license.req.LicenseAddReq;

/**
 * @author hiven
 */
public interface LicenseCreatorService {
  

    /**
     * <p>项目名称: true-license-demo </p>
     * <p>文件名称: LicenseCreatorService.java </p>
     * <p>方法描述: 生成证书 </p>
     * <p>创建时间: 2020/10/10 13:45 </p>
     *
     * @param param 证书创建参数
     * @return java.util.Map<java.lang.String, java.lang.Object>
     * @author hiven
     * @version 1.0
     */
    Map<String, Object> generateLicense(LicenseCreatorParam param);

    Map<String, Object> addLicense(LicenseAddReq licenseAddReq);

    License save(LicenseCreatorParam param);
    
    License getLicenseById(Long id);

    Page<License> licensePage(Integer page, Integer size, Integer status);

    License updatLicenseStatus(Long id,Integer status);
}
