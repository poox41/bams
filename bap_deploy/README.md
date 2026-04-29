## DAP 部署文件相关
镜像安装包位置
10.70.12.11:/run/dap_image

**注意：** 此为预先下载好的安装包，如需更新镜像需更改下面文件中的镜像版本。
- dap_base_images.txt # dap依赖镜像
- dap_code.txt # dap gitLab 项目
- dap_deploy_images.txt # dap服务镜像

### 一，文件结构
```text
.
├── README.md
├── dap # dap前后端项目及数据库部署
│   ├── dap-com-batch-imgenhance.yaml # 图片批量增强组件
│   ├── dap-com-imgenhance.yaml # 图片增强组件
│   ├── dap-com-mark.yaml # 标注组件
│   ├── dap-com-video-frame.yaml # 视频抽帧组件
│   ├── dap-complat.yaml # 组件平台
│   ├── dap-console.yaml # 中控台
│   ├── dap-predict-proxy.yaml # 推理服务代理
│   ├── dap-scheduler.yaml # 调度服务
│   ├── dap-visual.yaml # 可视化组件
│   ├── deploy-dap.yaml # dap后端主服务
│   ├── deploy-gateway.yaml # dap网管及Ui
│   ├── deployment_project.sh  # 部署前后端项目的脚本
│   ├── etcd.yaml
│   ├── find_image.sh
│   ├── init.sql
│   ├── mysql.yaml
│   └── nfs
│       ├── gssproxy-0.7.0-21.el7.x86_64.rpm
│       ├── keyutils-1.5.8-3.el7.x86_64.rpm
│       ├── libbasicobjects-0.1.1-32.el7.x86_64.rpm
│       ├── libcollection-0.7.0-32.el7.x86_64.rpm
│       ├── libevent-2.0.21-4.el7.x86_64.rpm
│       ├── libini_config-1.3.1-32.el7.x86_64.rpm
│       ├── libnfsidmap-0.25-19.el7.x86_64.rpm
│       ├── libpath_utils-0.2.1-32.el7.x86_64.rpm
│       ├── libref_array-0.1.5-32.el7.x86_64.rpm
│       ├── libtirpc-0.2.4-0.15.el7.x86_64.rpm
│       ├── libverto-libevent-0.2.5-4.el7.x86_64.rpm
│       ├── nfs-utils-1.3.0-0.61.el7.x86_64.rpm
│       ├── quota-4.01-17.el7.x86_64.rpm
│       ├── quota-nls-4.01-17.el7.noarch.rpm
│       ├── rpcbind-0.2.0-47.el7.x86_64.rpm
│       └── tcp_wrappers-7.6-77.el7.x86_64.rpm
├── dap_base_images.txt # dap依赖镜像
├── dap_code.txt # dap gitLab 项目名
├── dap_deploy_images.txt # dap服务镜像
├── deploy_dap.sh # 部署真个dap项目的简本
├── install-dap.sh
├── install_nfs_clinet.sh
├── install_nfs_server.sh
├── post_check.py # dap项目服务应用状态检测
├── pre_check.py # 前置GPU环境检测
├── keycloak # keycloak的helm部署包
├── premodel # 预训练模型
└── prometheus # prometheus 监控
    ├── config-map.yaml
    ├── cpu-node-exporter-daemonset.yaml
    ├── find_image.sh
    ├── gpu-node-exporter-daemonset.yaml
    ├── job-exporter-daemonset.yaml
    ├── node-exporter-daemonset.yaml
    ├── prometheus-deployment.yaml
    ├── prometheus-rbac.yml
    ├── prometheus-service.yaml
    ├── prometheus.sh # 部署prometheus脚本
    └── testpod.yaml

```
### 二、前置条件
- Dce405+ 或者k8s 19+
- DNS
- Dap部署包
- NFS服务(可选)
- GPU环境 (GPU节点打上 `hardware-type: NVIDIAGPU` labels)
- GPU驱动版本大于495.25.05以支持cuda11.5
- 资源定义文件代码(本项目)
- Docker 19+ (Docker 配置文件 overlay 项 20G+，不足时会影响大镜像推送)


### 三、部署脚本使用说明

#### 1，基础环境配置

- 运行
```shell
sh deploy_dap.sh [参数]
```
- 参数说明

| 参数  | 说明             | 使用场景              |
|:----|:---------------|:------------------|
| -s  | 下载代码和镜像压缩包     | 在dap开发/测试环境中，打包项目 |
| -l  | 解压镜像压缩包并推送至镜像仓 | 部署环境              |
| -d  | 部署各项目组件        | 开始部署dap项目         |


### 四，全流程部署
此流程适用于去网络隔离的客户现场部署。在部署DAP项目前，应具备`前置条件`的基础环境。
全流程大致分为以下步骤：
- 1,更改镜像配置文件，及环境变量。
- 2,将部署需要的镜像保存到本地。
- 3,将所需镜像上传到k8s集群的master节点。
- 4,解压镜像文件,并上传至私有镜像仓。
- 5,部署项目组件。
- 6,初始化数据库。
- 7,keyclock组件部署。
#### 1，更改镜像配置文件，及环境变量
- 更改镜像配置文件
配置文件有三个

**dap_base_images.txt** 基础镜像文件

该文件为dap项目依赖的基础镜像清单,初次部署时需全部保存和上传至私有镜像仓。
如镜像仓已有镜像版本且无更新，需使用 `#` 号注释或删除对应镜像，只保留更新镜像。

**dap_deploy_images.txt** DAP服务镜像
该文件为dap项目主服务镜像清单,变动比较频繁,初次部署时需全部保存和上传至私有镜像仓。
后续有镜像版本更新更改对应版本即可。
如镜像仓已有镜像版本无更新，需使用 `#` 号注释或删除对应镜像即可。

**dap_code.txt**  dap gitLab 项目code
属于项目交付资产,交付时使用。其他情景可以删除或注释掉里面的项目。

**注意事项**
1，注意输入格式，对于不需要更新的镜像/项目可以使用`#`注释，也可删除。
2，镜像名改动会导致 yaml部署文件找不到对应的镜像。更改镜像名应同时更改yaml文件的镜像。


- 更改环境变量
环境变量在 `deploy_dap.sh` 中
```shell
## 镜像，代码文件配置项
export DAP_BASE_IMAGE_FILE="dap_base_images.txt"
export DAP_DEPLOY_IMAGE_FILE="dap_deploy_images.txt"
export DAP_CODE_FILE="dap_code.txt"

# 项目文件保存路径配置。
# -s 保存镜像时，会将项目代码和镜像打包到该路径下。
# -l load镜像时，会将该路径下 ./image 目录下的镜像压缩包解压 并上传至镜像仓。
export DAP_SAVE_PATH="/tmp/dap"

# 上传的镜像仓配置
# 镜像仓地址,用户名,密码
export REGISTRY="10.29.114.26"
export REG_USER="admin"
export REG_PWD="changeme"

# NFS 配置，该配置用户使用dap进行 nfs安装时使用。centos建议使用yum 进行nfs 服务端和客户端的安装。
# 运行访问 nfs server 的网段
export NFS_SERVER_SEGMENT="10.23.22.0/24"
# nfs server 地址
export NFS_SERVER="10.23.22.62"
# nfs 挂载路径
export NFS_DIRECTORY="/Nfs-data"


# 部署K8s配置
# 项目部署的namespace，默认为dap-system
export NAMESPACE="dap-system"
# 是否使用了 DX_INSIGHT插件
export DX_INSIGHT="false"
# K8s 集群IP数组
export K8S_CLUSTER_IPS=(10.70.12.11 10.70.12.12 10.70.12.13)
export K8S_CLUSTER_GPU_IPS=(10.70.12.11 10.70.12.12 10.70.12.13)
# k8s master节点IP
export K8S_MASTER_IP="10.70.8.11"

# 需要接入外部数据库时修改
export DATABASE_MYSQL_URL="mysql"
export ETCD_URL="etcd0"
```

#### 2，打包代码及镜像
```shell
sh deploy_dap.sh -s
```

#### 3，将打包好的项目发送至部署服务器
可参考一下步骤发送项目文件
```shell
# 1，打包整体dap项目(包含部署脚本)
tar -zcvf dap.tar.gz dap 
# 2，传输打包文件至部署服务器
scp -r dap.tar.gz user@ip
# 3，解压项目文件
tar -zxvf dap.tar.gz
```
因整体项目文件较大，也可单文件传输

**注意：** 上传的目标文件夹路径 如和 `DAP_SAVE_PATH` 不同，需更改DAP_SAVE_PATH环境变量为目标文件夹地址
，并且镜像应该在该路径下 ./image/ 目录下。
如：/run/dap/image/{镜像压缩包}，DAP_SAVE_PATH=/run/dap/


#### 4，加载镜像并将镜像push到部署环境依赖的镜像仓
```shell
sh deploy_dap.sh -l
```

#### 5，开始部署dap项目
```shell
sh deploy_dap.sh -d
```
执行上面命令后，会给出相应提示，需要部署什么服务
部署服务列表

| 编号  | 服务               | 说明                |
|:----|:-----------------|:------------------|
| 1   | 安装Nfs服务端         | 项目基础依赖,可自行通过yum构建 |
| 2   | 安装Nfs客户端         | 项目基础依赖,可自行通过yum构建 |
| 3   | 部署mysql服务        | 部署mysql服务         |
| 4   | 部署prometheus监控服务 | 监控服务              |
| 5   | 部署dap服务          | DAP前后端应用          |

**说明：**
- 1，安装Nfs服务端
推荐yum自行构建。使用此脚本构建，需将该项目上传到作为nfs服务节点的服务器。然后配置nfs相关的环境变量。
- 2，安装Nfs服务端
推荐yum自行构建。使用此脚本构建，需将该项目上传到作为nfs客户端的服务器。然后配置nfs相关的环境变量。
- 4，部署mysql服务
更改mysql.yaml的数据挂载目录
使用yaml创建mysql deployment
- 4，部署prometheus监控服务 
1，更改 prometheus/config-map.yaml 文件。更改`prometheus`和`nvidia-exporter`的targets 地址。
2，`sh prometheus.sh` 执行部署脚本。
- 4，部署dap服务
1，更改各个yaml文件的配置变量
2,执行 `sh deployment_project.sh` 部署脚本。
**注意：**   
1，Nfs服务可通过yum自行构建，挂载客户端 /nfs 目录即可。这里只提供这种构建能力，但不推荐使用。
2，此步骤为DAP初始化部署时的完整步骤，运维阶段只需关注 阶段4 `部署dao服务`。  
3，DAP前后端版本发布时，需将最新版本另外打 `latest` 标签并推送至镜像仓，此时运行步骤5 才会更新镜像。打`latest`标签的过程 可以利用 `sh deploy_dap.sh -l`
4，dap服务部署，必须在所有部署节点挂载好 nfs服务后执行，不然会因延迟导致dap服务部分文件丢失。


#### 6.初始化数据
#### 1,初始化Mysql数据
链接mysql服务器，在dap数据库中，执行 dap/init.sql 中的初始化语句。
#### 2,预制模型文件
手动添加该目录
将预制模型文件 ./premodel 中文件辅助到下面目录
`/nfs/dap/data/.dap/pretrain-models/`
目录下预制的文件列表

| 文件名        | 详情  | 说明            |
|------------|-----|---------------|
| yolov5s.pt |     | yolov5预训练模型文件 |
| yolov5m.pt |     | yolov5预训练模型文件 |
| yolov5l.pt |     | yolov5预训练模型文件 |
| yolov5x.pt |     | yolov5预训练模型文件 |

#### 7.KeyCloak部署
**注：** 需外接KeyCloak进行登陆的执行此步骤，不许的可忽略此步骤。dap有自己的认证体系。
如需要使用keycloak登录，修改t_cms_settings表执行sql：
```sql
INSERT INTO t_cms_settings (created_at, updated_at, deleted_at, deleted, id, config_type, config_key, config_value, used_value, `desc`)
VALUES (1648883625.16675, 1648883625.16675, 1648883625.16675, 0, '0a73198d-8789-48fd-ad4c-6ec645deb28b', 'LOGIN', 'TYPE', 'KeyCloak', null, '登录配置');
```
操作步骤

1，在mysql中新建keycloak数据库

2，使用dap_deploy下的keycloak，修改value.yaml的配置，使用helm install keycloak keyloak -n dap-system

3，上传themes文件到/nfs/keycloak下

4，在keycloak中新建realm：
![img.png](image/img1.png)

realm的name对应KEYCLOAK_REALMS环境变量
![img.png](image/img2.png)

5，在新创建的realm下的clients菜单点击Create
![img.png](image/img3.png)
![img.png](image/img4.png)
ClientId对应KEYCLOAK_CLIENT_ID变量

6，创建后修改配置如下，并点击保存
![img.png](image/img5.png)

7，查看credentials的secret，作为KEYCLOAK_CLIENT_SECRET的值
![img.png](image/img6.png)

8.查看keycloak service
![img.png](image/img7.png)

9.在dap-server增加环境变量：

```yaml
- name: KEYCLOAK_BASE_URL
  value: ‘http://10.18.30.122:35343/auth’ # keycloak的service地址
- name: KEYCLOAK_CLIENT_ID
  value: dap-server
- name: KEYCLOAK_REALMS
  value: dap-dev
- name: KEYCLOAK_CLIENT_SECRET
  value: udwZYRUwAgHmpOrmSUEYtoirnYxq4oer
```

### 五，版本升级
对于已经部署好的DAP项目进行版本升级。只需关注部署DAP部分即可

操作步骤如下：
- 1,更改镜像配置文件，及环境变量。
- 2,将部署需要的镜像保存到本地。
- 3,将所需镜像上传到k8s集群的master节点。
- 4,解压镜像文件,并上传至私有镜像仓。
- 5,部署项目组件。

#### 1，更改镜像配置文件，及环境变量。
- 更改dap_code.txt 文件
基础镜像如果未变动只需关注**dap_code.txt** 文件即可。其他两个.txt文件的内容使用 `#`注释掉

- 更改环境变量
如果脚本延用的是全流程里的脚本，只需注意 `DAP_SAVE_PATH`解压路径即可。
如果脚本遗失，请参考全流程 环境变量配置。

#### 2，更改镜像配置文件，及环境变量。
参看全流程

#### 3，将所需镜像上传到k8s集群的master节点。
参看全流程
#### 4，解压镜像文件,并上传至私有镜像仓。
#### 5，部署项目组件。
在部署项目时，无需再安装nfs和部署prometheus。
只需 
```shell
sh deploy_dap.sh -d
# 选择选项4即可
```

### 七，常见问题汇总
- 部署服务后应用没有得到更新
  可能为给新的镜像打上 `latest`标签并push到镜像仓，核对deploy使用镜像的id 是否和新发布版本一致。
- 部署服务后需要修改t_cms_micro_service表数据的service_host为当前服务部署ip和端口
- 部署后通过域名找不到服务，检查corndns是否正常启动。例如：dap-gateway 找不到 mysql:3306 服务地址。
