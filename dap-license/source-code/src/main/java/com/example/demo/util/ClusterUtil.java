package com.example.demo.util;

import de.schlichtherle.license.LicenseContentException;
import lombok.extern.slf4j.Slf4j;

@Slf4j
public class ClusterUtil {
    private static final String DEFAULT_NAMESPACE = "kube-system";
    private static final String KUBERNETES_ENDPOINT = "https://kubernetes.default.svc";
    // private static final String KUBERNETES_ENDPOINT = "https://192.168.1.8:6443";
    private static final String TOKEN_PATH = "/var/run/secrets/kubernetes.io/serviceaccount/token";

    // private static String token =
    // "eyJhbGciOiJSUzI1NiIsImtpZCI6Im10UmE4ZU5GSUNhT1hBMURWenp2aHBSVUlJekE4NmFlWEhOZVFxNGtfaXcifQ.eyJhdWQiOlsiaHR0cHM6Ly9rdWJlcm5ldGVzLmRlZmF1bHQuc3ZjLmNsdXN0ZXIubG9jYWwiXSwiZXhwIjoxNzg0NzA0NTYyLCJpYXQiOjE3NTMxNjg1NjIsImlzcyI6Imh0dHBzOi8va3ViZXJuZXRlcy5kZWZhdWx0LnN2Yy5jbHVzdGVyLmxvY2FsIiwianRpIjoiNTEzYjU4NTUtMWZiNi00ZWQyLWEyODItZjE0MThiODBlYjM2Iiwia3ViZXJuZXRlcy5pbyI6eyJuYW1lc3BhY2UiOiJkZWZhdWx0Iiwibm9kZSI6eyJuYW1lIjoiZGViaWFuIiwidWlkIjoiYjVhN2RmYjctNzVjOC00MDkyLTg5ZGQtZTkwNTRiYTJlZDhhIn0sInBvZCI6eyJuYW1lIjoibmdpbngtZGVwbG95bWVudC02Yjc3YzRjNjc4LXc3a214IiwidWlkIjoiM2RkOGY4NjgtMmQ2Yy00YmExLWEwMTUtMGQyZWE0YTAwZjYwIn0sInNlcnZpY2VhY2NvdW50Ijp7Im5hbWUiOiJkZWZhdWx0IiwidWlkIjoiM2JlODg5YjgtZTA0NS00YWEwLWE2MjEtNGQ4YmI3MDRkOWIwIn0sIndhcm5hZnRlciI6MTc1MzE3MjE2OX0sIm5iZiI6MTc1MzE2ODU2Miwic3ViIjoic3lzdGVtOnNlcnZpY2VhY2NvdW50OmRlZmF1bHQ6ZGVmYXVsdCJ9.Av2VtXQO0J9yblQ1Fsk4h1qtT-t5aMGY0F9MMXEATWhN-2-StTCI2gOzDxeAZm4IRzAqHiDWBXQ59QTlYDzslVo6XOgocp28WLjOF_fF7Lnxaa7ENMpZpsY8jOR4-rYzlQ3YwuIl5bvs0gsWqDgPspGsTqUs0GJl_aNf88AjKTrO7I4PbscXUxsOiidITh1Z07j6pJbaeDJYlwinM4bXA0ewEOVgQfH6OncbZTR1Uz-KHFmUqfA1qisvAsPNTn5YNE3byiVx_craavfdN-wbmPeJYZdO6IqDiWrxOkW-ENxJjju0T2LUZ9ySGOjXev-gHXjkkxUs7T0EgSv6BpfimA";

    public static String getNamespaceUUID() {
        // 读取token
        String token = "";
        try {
            java.nio.file.Path path = java.nio.file.Paths.get(TOKEN_PATH);
            token = new String(java.nio.file.Files.readAllBytes(path));
        } catch (Exception e) {
            e.printStackTrace();
            return "";
        }

        try {
            java.net.URL url = new java.net.URL(KUBERNETES_ENDPOINT + "/api/v1/namespaces/" + DEFAULT_NAMESPACE);
            java.net.HttpURLConnection conn = (java.net.HttpURLConnection) url.openConnection();
            conn.setRequestMethod("GET");
            conn.setRequestProperty("Authorization", "Bearer " + token);
            conn.setRequestProperty("Accept", "application/json");
            conn.setConnectTimeout(3000);
            conn.setReadTimeout(3000);
            conn.setDoInput(true);
            // 跳过证书校验（仅用于示例，生产环境请正确处理证书）
            if (conn instanceof javax.net.ssl.HttpsURLConnection) {
                javax.net.ssl.HttpsURLConnection httpsConn = (javax.net.ssl.HttpsURLConnection) conn;
                httpsConn.setSSLSocketFactory(getTrustAllSslSocketFactory());
                httpsConn.setHostnameVerifier((hostname, session) -> true);
            }
            int code = conn.getResponseCode();
            if (code == 200) {
                try (java.io.InputStream is = conn.getInputStream();
                        java.io.ByteArrayOutputStream baos = new java.io.ByteArrayOutputStream()) {
                    byte[] buffer = new byte[1024];
                    int len;
                    while ((len = is.read(buffer)) != -1) {
                        baos.write(buffer, 0, len);
                    }
                    String json = baos.toString("UTF-8");
                    log.info(json);
                    // 简单解析metadata.uid
                    int idx = json.indexOf("\"uid\":");
                    if (idx != -1) {
                        int start = json.indexOf('"', idx + 6) + 1;
                        int end = json.indexOf('"', start);
                        return json.substring(start, end);
                    }
                }
            } else {
                throw new LicenseContentException(String.format("License服务器无法获取集群Code:Request Code : %d", code));
            }
        } catch (Exception e) {
            e.printStackTrace();
        }
        return "";
    }

    // 跳过证书校验的SSLSocketFactory（仅用于示例）
    private static javax.net.ssl.SSLSocketFactory getTrustAllSslSocketFactory() {
        try {
            javax.net.ssl.TrustManager[] trustAllCerts = new javax.net.ssl.TrustManager[] {
                    new javax.net.ssl.X509TrustManager() {
                        public java.security.cert.X509Certificate[] getAcceptedIssuers() {
                            return null;
                        }

                        public void checkClientTrusted(java.security.cert.X509Certificate[] certs, String authType) {
                        }

                        public void checkServerTrusted(java.security.cert.X509Certificate[] certs, String authType) {
                        }
                    }
            };
            javax.net.ssl.SSLContext sc = javax.net.ssl.SSLContext.getInstance("SSL");
            sc.init(null, trustAllCerts, new java.security.SecureRandom());
            return sc.getSocketFactory();
        } catch (Exception e) {
            e.printStackTrace();
        }
        return null;
    }

    public static String getClusterCode() {
        String namespaceUUID = getNamespaceUUID();
        // String namespaceUUID = "57673b76-ea33-4d7a-a721-09216b9d415f";
        if (namespaceUUID != null && !namespaceUUID.isEmpty()) {
            try {
                java.security.MessageDigest digest = java.security.MessageDigest.getInstance("SHA-256");
                byte[] hash = digest.digest(namespaceUUID.getBytes("UTF-8"));
                StringBuilder hexString = new StringBuilder();
                for (byte b : hash) {
                    String hex = Integer.toHexString(0xff & b);
                    if (hex.length() == 1) {
                        hexString.append('0');
                    }
                    hexString.append(hex);
                }
                return hexString.toString();
            } catch (Exception e) {
                e.printStackTrace();
            }
        }
        return "";
    }

    public static String getK8SVersion() {
        try {
            java.net.URL url = new java.net.URL(KUBERNETES_ENDPOINT + "/version");
            java.net.HttpURLConnection conn = (java.net.HttpURLConnection) url.openConnection();
            conn.setRequestMethod("GET");
            conn.setRequestProperty("Accept", "application/json");
            conn.setConnectTimeout(3000);
            conn.setReadTimeout(3000);
            conn.setDoInput(true);
            // 跳过证书校验（仅用于示例，生产环境请正确处理证书）
            if (conn instanceof javax.net.ssl.HttpsURLConnection) {
                javax.net.ssl.HttpsURLConnection httpsConn = (javax.net.ssl.HttpsURLConnection) conn;
                httpsConn.setSSLSocketFactory(getTrustAllSslSocketFactory());
                httpsConn.setHostnameVerifier((hostname, session) -> true);
            }
            int code = conn.getResponseCode();
            if (code == 200) {
                try (java.io.InputStream is = conn.getInputStream();
                        java.io.ByteArrayOutputStream baos = new java.io.ByteArrayOutputStream()) {
                    byte[] buffer = new byte[1024];
                    int len;
                    while ((len = is.read(buffer)) != -1) {
                        baos.write(buffer, 0, len);
                    }
                    String json = baos.toString("UTF-8");
                    log.info(json);
                    // 简单解析metadata.uid
                    int idx = json.indexOf("\"gitVersion\":");
                    if (idx != -1) {
                        int start = json.indexOf('"', idx + 13) + 1;
                        int end = json.indexOf('"', start);
                        return json.substring(start, end);
                    }
                }
            }
        } catch (Exception e) {
            e.printStackTrace();
        }
        return "";
    }

}
