云端部分，
执行命令：
nohup python3 web_app.py --config localconfig.yaml &
本地模型的配置信息在src/localconfig.yaml中指定，具体的模型文件路径在ollama的默认模型目录下
llm:
  # OpenAI 兼容接口配置（可改为本地或代理服务，例如 vLLM/Ollama/fastchat 等）
  base_url: "http://localhost:11434/v1"
  api_key: ""
  model: "alibayram/Qwen3-30B-A3B-Instruct-2507:latest"
  request_timeout: 3600
  max_retries: 3