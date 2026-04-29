// src/services/license.service.js
import axios from 'axios';

export function getLicenseStatus() {
  return axios.get('/dap-license/license/check');
}

export function activateLicenseAPI(licenseBase64Code) {
  const formData = new FormData();
  formData.append('licenseBase64Code', licenseBase64Code);
  return axios.post('/dap-license/license/import', formData);
}
