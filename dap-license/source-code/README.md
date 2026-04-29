# 接口文档


## 管理端

host = 153.35.82.15:31117

分页查询：

``` bash
curl --location {host}/license/page?status=1
```

详情：
``` bash
curl --location {host}/license/1
```

更新license状态：

``` bash
curl -XPATCH --location {host}/license/page?status=1
```

创建license:

``` bash
curl -XPOST --location {host}/license
--data '{
  "issuedTime": "2025-07-28 00:00:00",
  "expiryTime": "2026-07-15 23:59:59",
  "subject": "15345",
  "description": "低版本k8sd",
  "kind": "base64",
  "userName":"xx",
  "email":"xxx",
  "phone":"xxx",
  "company":"xx",
  "productName":"DAP",
  "clusterCode": "5ab173e1456deb002c22c26dd00570b89c70934b5f7a9366e1ad3ffe6f776105"
}'
```




## 客户端

host= 153.35.82.15:30224/dap-license

1. 获取license状态接口

调用：

``` bash
curl --location 'http://${host}/license/check'
```
---
response:
```
{
    "msg": "系统未获得授权",
    "status": false
}
```
``` bash
{
    "msg": "License有效期：2025-07-15 16:00:00 - 2026-07-16 15:59:59",
    "content": {
        "holder": null,
        "issuer": null,
        "subject": "xxx License",
        "issued": "2025-07-15T16:00:00.000+00:00",
        "notBefore": "2025-07-15T16:00:00.000+00:00",
        "notAfter": "2026-07-16T15:59:59.000+00:00",
        "consumerType": "user",
        "consumerAmount": 1,
        "info": "这是给xxx公司的licens授权",
        "extra": null
    },
    "status": true
}
```


2. 添加license接口

``` bash
curl --location 'http://${host}/license/import' \
--form 'licenseBase64Code=""' \
--form 'file=@""'

```
---
``` bash
{
    "content": {
        "holder": null,
        "issuer": null,
        "subject": "xxx License",
        "issued": "2025-07-15T16:00:00.000+00:00",
        "notBefore": "2025-07-15T16:00:00.000+00:00",
        "notAfter": "2026-07-16T15:59:59.000+00:00",
        "consumerType": "user",
        "consumerAmount": 1,
        "info": "这是给xxx公司的licens授权",
        "extra": null
    },
    "status": true
}

```