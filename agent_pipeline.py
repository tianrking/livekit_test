import logging
import os
from dotenv import load_dotenv

from livekit.agents import (
    AutoSubscribe,
    JobContext,
    WorkerOptions,
    cli,
)
from livekit.agents import Agent, AgentSession
from livekit.plugins import deepgram, openai, silero

load_dotenv()
logger = logging.getLogger("siliconflow-agent")

class MyAgent(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions="你是一个中文语音助手。请用中文简短回答，不要长篇大论。",
        )

async def entrypoint(ctx: JobContext):
    # 1. 连接 LiveKit
    print("--- [DEBUG] 正在连接 LiveKit... ---")
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)
    await ctx.wait_for_participant()

    # --- ✨ 硅基流动 + Deepgram 修复版 Pipeline ✨ ---
    session = AgentSession(
        # VAD: 听觉检测
        vad=silero.VAD.load(),

        # 1. 耳朵 (STT): 修复了报错的核心！
        # 必须指定 model="nova-2" (它支持中文)，不要用默认的 nova-3
        stt=deepgram.STT(model="nova-2", language="zh-CN"),

        # 2. 大脑 (LLM): 硅基流动 (SiliconFlow)
        llm=openai.LLM(
            # 指向硅基流动 API
            base_url="https://api.siliconflow.cn/v1",
            
            # 读取 .env 中的 Key
            api_key=os.getenv("SILICONFLOW_API_KEY"),
            
            # 推荐使用 DeepSeek V3 (当前最强) 或 Qwen/Qwen2.5-72B-Instruct
            model="deepseek-ai/DeepSeek-R1-0528-Qwen3-8B", 
        ),

        # 3. 嘴巴 (TTS): 继续用 Deepgram
        # 注意：Deepgram 的中文 TTS 还在实验中，如果觉得声音奇怪，
        # 是因为我们为了不走梯子而妥协使用了 Deepgram。
        tts=deepgram.TTS(model="aura-asteria-en"), 
    )
    # -------------------------------

    await session.start(room=ctx.room, agent=MyAgent())

    print("--- [DEBUG] 硅基流动修复版已启动 ---")
    await session.generate_reply(
        instructions="热情地打招呼，说：你好！我是基于 DeepSeek V3 的超级助手，听力已修复！"
    )

if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))