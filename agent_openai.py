import os

# ================= ⚡️ 网络强力配置区 (Hysteria 适配) =================
# 1. 强行设置代理 (根据你的 Hysteria 日志，HTTP 端口是 5098)
#    这样 OpenAI 的请求会自动走你的梯子
PROXY_URL = "http://127.0.0.1:5098"
os.environ["HTTP_PROXY"] = PROXY_URL
os.environ["HTTPS_PROXY"] = PROXY_URL

# 2. 强行设置白名单 (LiveKit 直连)
#    防止 LiveKit 的视频/音频流被塞进代理导致连接失败
os.environ["NO_PROXY"] = "livekit.cloud,*.livekit.cloud,localhost,127.0.0.1,0.0.0.0"
# ===================================================================

import logging
from dotenv import load_dotenv
from livekit.agents import (
    AutoSubscribe,
    JobContext,
    WorkerOptions,
    cli,
)
from livekit.agents import Agent, AgentSession
from livekit.plugins import openai, silero

# 加载 .env 文件中的 Key
load_dotenv(dotenv_path=".env")

logger = logging.getLogger("openai-pipeline")

# 定义机器人的“人设”
class MyOpenAIAgent(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions="你是一个中文语音助手。请用中文简短回答，不要超过两句话。性格活泼。",
        )

async def entrypoint(ctx: JobContext):
    print("--- [DEBUG] 正在连接 LiveKit 房间 (直连模式)... ---")
    
    # 1. 连接到 LiveKit 房间
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)
    
    print("--- [DEBUG] 连接成功！等待用户加入... ---")
    
    # 2. 等待用户拨通电话
    participant = await ctx.wait_for_participant()
    
    print(f"--- [DEBUG] 用户 {participant.identity} 已加入，正在初始化大脑... ---")

    # 3. 组装 Pipeline (听 -> 想 -> 说)
    session = AgentSession(
        # VAD: 听觉神经 (判断你什么时候说完)
        vad=silero.VAD.load(),
        
        # 耳朵: 使用 OpenAI Whisper (需要代理)
        stt=openai.STT(),
        
        # 大脑: 使用 GPT-4o-mini (便宜、快速、聪明)
        llm=openai.LLM(model="gpt-4o-mini"),
        
        # 嘴巴: 使用 OpenAI TTS (Alloy声音)
        tts=openai.TTS(voice="alloy"),
    )

    # 4. 启动会话 (注意：这里修复了你之前的参数报错)
    # 必须显式使用关键字参数 room=..., agent=...
    await session.start(room=ctx.room, agent=MyOpenAIAgent())

    # 5. 主动打招呼
    print("--- [DEBUG] 正在生成开场白 (走代理)... ---")
    await session.generate_reply(
        instructions="热情地向用户打招呼，并告诉他：网络代理已经配置完美，我们可以流畅对话了！"
    )

if __name__ == "__main__":
    # 启动应用
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))