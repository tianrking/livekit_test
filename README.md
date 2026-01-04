# 环境变量使用说明

## 快速开始

### 1. 复制模板创建环境变量文件

```bash
cp .env.example .env
```

### 2. 填写真实的 API 密钥

编辑 `.env` 文件，替换以下占位符：

```bash
# LiveKit Cloud 配置
LIVEKIT_URL=wss://your-livekit-url.livekit.cloud  # 替换为你的 LiveKit URL
LIVEKIT_API_KEY=your_api_key_here                  # 替换为你的 API Key
LIVEKIT_API_SECRET=your_api_secret_here            # 替换为你的 API Secret

# OpenAI 配置
OPENAI_API_KEY=sk-your-openai-api-key-here        # 替换为你的 OpenAI Key

# 硅基流动配置 (agent_pipeline.py 使用)
SILICONFLOW_API_KEY=your-siliconflow-api-key-here # 替换为你的硅基流动 Key
```

### 3. 运行项目

```bash
# 安装依赖（如果还没装）
uv sync

# 方式一: 使用 OpenAI (STT + LLM + TTS)
uv run python agent_openai.py

# 方式二: 使用硅基流动 + Deepgram Pipeline (推荐)
uv run python agent_pipeline.py dev
```

---

## 安全说明

| 文件 | 状态 | 说明 |
|------|------|------|
| `.env` | ❌ 会被 git 忽略 | 存放真实密钥，**永不提交** |
| `.env.example` | ✅ 已提交 | 模板文件，无真实密钥 |

### 关键规则
- `.env` 已在 [.gitignore](.gitignore:3) 中配置，防止密钥泄露
- `.env.example` 作为模板提交到仓库，方便其他开发者
- 不要在代码中硬编码 API 密钥

---

## 获取密钥

| 服务 | 用途 | 获取地址 |
|------|------|----------|
| LiveKit | 实时音视频通信 | https://cloud.livekit.io |
| OpenAI | STT + LLM + TTS | https://platform.openai.com/api-keys |
| 硅基流动 | LLM (降低成本) | https://cloud.siliconflow.cn |

### 成本说明

- **硅基流动** 提供 DeepSeek V3、Qwen 等国产大模型，**成本远低于 OpenAI**
- 推荐 `agent_pipeline.py` 方案：硅基流动(LLM) + Deepgram(STT/TTS)，性价比高
