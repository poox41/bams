## 介绍
dap网关，内置dap的代理规则，包括静态资源和一些动态服务

## 部署
nginx配置文件在 `/dap-gateway/internal/service/discovery/nginx.conf`
初始化代码 `/dap-gateway/internal/utils/initdap.go`
### 环境变量
- MYSQLDSN 数据库dsn配置
- KUBEDNS 部署在kube-system下的kubedns的svc名称
- V1 部署在dap-system下的dap-server服务的svc名称
## 关于

`dap-base` 是基于 [Gin的一个API开源项目](https://github.com/xinliangnote/go-gin-api) 做的修改。

集成组件：

1. 支持 [rate](https://golang.org/x/time/rate) 接口限流 
2. 支持 panic 异常时邮件通知 
3. 支持 [cors](https://github.com/rs/cors) 接口跨域 
4. 支持 [Prometheus](https://github.com/prometheus/client_golang) 指标记录 
5. 支持 [Swagger](https://github.com/swaggo/gin-swagger) 接口文档生成 
   使用方式,在项目根目录下执行: `./scripts/swagger.sh`
6. 支持 trace 项目内部链路追踪 
7. 支持 [pprof](https://github.com/gin-contrib/pprof) 性能剖析
8. 支持 errno 统一定义错误码 
9. 支持 [zap](https://go.uber.org/zap) 日志收集 
   目前是标准输出json格式日志，里面包含trace信息
11. 支持 [gorm](https://gorm.io/gorm) 数据库组件
12. 支持 RESTful API 返回值规范

## 目录结构：
```bash
├── assets                ## 静态资源
│   ├── bootstrap
│   └── templates
├── cmd                   ## main文件入口
│   ├── ...
├── configs               ## 配置文件
├── docs                  ## swagger文档
├── internal              ## 业务目录
│   ├── api               ## api
│   ├── code              ## 错误码定义
│   ├── metrics           ## 监控项定义
│   ├── model             ## ORM模型文件定义
│   ├── pkg               ## 内部使用的 package
│   ├── proposal          ## 提案
│   ├── router            ## 统一路由配置
│   ├── service          ## 通用代码
│   └── storage           ## ORM设置
├── pkg                   ## 可供外部使用的 package
│   ├── ...
└── scripts               ## 脚本程序`
```

## 开发姿势
建议：路由注册在`internal/router`, 视图代码统一写在 `internal/api/`下，通用业务代码写在`internal/service`, Model关系定义在`internal/model`
