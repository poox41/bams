# 论文智能体系统部署文档 (System Deployment Guide)
文档版本： V1.1
适用架构： 端云协同 (Edge-Cloud Collaboration)
## 1. 边端部署 (Edge Side)
边端设备（如 AI PC）承载本地模型推理服务与用户交互界面。

### 1.1 环境准备
操作系统：Windows 10/11

基础环境：Python 3.x, Node.js (建议 v16+)

硬件要求：Intel Core Ultra 或具备 NPU 加速能力的设备

### 1.2 模块一：本地模型服务 (Model Backend)
负责加载本地 NPU 模型并提供接口。

代码路径：main_gpu.py 所在目录

配置修改：

打开 main_gpu.py。

修改 initialize_model() 函数中的 model_path（需修改两处）。

当前配置：

``` Python
 model_path = r"C:\Users\ai\DeepSeek-R1-Distill-Llama-8B-int4-ov-npu"
```
启动命令：
``` PowerShell
  # 在代码根目录下执行
  python main_gpu.py
```
### 1.3 模块二：前端用户界面 (Frontend UI)
基于 Vue.js 的可视化交互界面。

项目根目录：C:\Users\ai\Desktop\论文智能体\EDGE\aithesis

(注：请确保操作是在 aithesis 根目录下，而不是 src 目录下，因为 package.json 通常位于根目录)

配置文件：

检查项目下的 .env 文件或 src/api 相关配置，确保后端接口地址（Base URL）指向本地 Python 服务（通常是 http://localhost:5000 或类似端口）。
部署步骤：

安装依赖 (首次运行需执行)：

``` PowerShell

 cd C:\Users\ai\Desktop\论文智能体\EDGE\aithesis
 npm install
启动开发服务：

PowerShell

 npm run dev
(注：如果项目使用 Vue CLI，命令可能是 npm run serve，具体请查看 package.json 中的 scripts 字段)
```
访问地址：

启动成功后，通常访问：http://localhost:5173 或 http://localhost:8080。

## 2. 云端部署 (Cloud Side)
云端负责处理高算力需求的 LLM 请求（基于 Ollama/vLLM）。

### 2.1 环境准备
操作系统：Linux Server

依赖服务：Ollama

代码目录：test/lunwen

### 2.2 服务配置
配置文件：test/lunwen/localconfig.yaml

核心配置：

``` YAML
  llm:
    base_url: "http://localhost:11434/v1" # Ollama 接口地址
    api_key: ""
    model: "alibayram/Qwen3-30B-A3B-Instruct-2507:latest" # 需与 ollama list 一致
```
模型拉取：
``` Bash
  ollama pull alibayram/Qwen3-30B-A3B-Instruct-2507:latest
```
### 2.3 启动服务
``` Bash
cd test/lunwen
# 后台静默启动
nohup python3 web_app.py --config localconfig.yaml &
```
## 3. 服务联调检查清单 (Checklist)
[Edge] main_gpu.py 启动无报错，显示 "正在初始化模型..." 并成功加载。

[Cloud] web_app.py 进程存在，且 Ollama 服务端口 (11434) 正常监听。

[Frontend] Vue 项目启动后，浏览器控制台 (F12 -> Network) 无跨域 (CORS) 错误或 404 连接错误。
