# backend/main.py
import json
import os
import asyncio
import base64
import requests
# web通信
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
# 加载live2d
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from pathlib import Path

# for sreaming TTS
from for_stream.sentence_divider import SentenceDivider
from for_stream.tts_streaming import StreamingTTSHandler
from fastapi.responses import StreamingResponse


# 定义路径
BASE_DIR = Path(__file__).resolve().parent  # 指向项目根目录
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"

app = FastAPI()
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)

# 允许跨域（便于本地开发）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ========== 配置（请根据你的实际环境修改） ==========

GPT_SOVITS_URL = "http://127.0.0.1:9880/tts"
MCP_HTTP_URL = "http://localhost:8002/chat"
# MCP_HTTP_URL_stream = "http://localhost:8002/chat_stream"

VOICE_CONFIG = {
    "Roxy": {
        "ref_audio_path": "E:\\VscodeProject\\MyfinalProject-full\\data\\raw_audio\\funinna.mp3_0000000000_0000142080.wav",
        "prompt_text": "该站在那里做什么？该不会是因为过于激动。说不出话了吧，没错。站在你面前的就是枫丹",
        "prompt_lang": "zh"
    },
    "voice_1": {
        "ref_audio_path": "D:/GPT-SoVITS/reference/voice1_ref.wav",
        "prompt_text": "测试音色1",
        "prompt_lang": "zh"
    },
    "voice_2": {
        "ref_audio_path": "D:/GPT-SoVITS/reference/voice2_ref.wav",
        "prompt_text": "",
        "prompt_lang": "zh"
    },
    "voice_3": {
        "ref_audio_path": "D:/GPT-SoVITS/reference/voice3_ref.wav",
        "prompt_text": "",
        "prompt_lang": "zh"
    },
}

TTS_ENGINES = {
    "gpt-sovits": {
        "name": "GPT-SoVITS",
        "handler": "gpt_sovits",
        # 音色列表与配置（你原有的 VOICE_CONFIG）
        "voices": {
            "Roxy": {
                "ref_audio_path": "E:\\VscodeProject\\MyfinalProject-full\\data\\raw_audio\\funinna.mp3_0000000000_0000142080.wav",
                "prompt_text": "该站在那里做什么？该不会是因为过于激动。说不出话了吧，没错。站在你面前的就是枫丹",
                "prompt_lang": "zh"
            },
            "voice_1": {
                "ref_audio_path": "D:/GPT-SoVITS/reference/voice1_ref.wav",
                "prompt_text": "测试音色1",
                "prompt_lang": "zh"
            },
            "voice_2": {
                "ref_audio_path": "D:/GPT-SoVITS/reference/voice2_ref.wav",
                "prompt_text": "",
                "prompt_lang": "zh"
            },
            "voice_3": {
                "ref_audio_path": "D:/GPT-SoVITS/reference/voice3_ref.wav",
                "prompt_text": "",
                "prompt_lang": "zh"
            }
        }
    },
    "edge-tts": {
        "name": "Edge TTS (Microsoft)",
        "handler": "edge_tts",
        "voices": {
            "Xiaoxiao (女)": "zh-CN-XiaoxiaoNeural",
            "Yunxi (男)": "zh-CN-YunxiNeural",
            "Xiaoyi (女)": "zh-CN-XiaoyiNeural",
            "Yunyang (男)": "zh-CN-YunyangNeural"
        }
    },
    "edge-tts-nonestreaming": {
        "name": "Edge TTS 流式",
        "handler": "edge_tts",
        "voices": {
            "Xiaoxiao (女)": "zh-CN-XiaoxiaoNeural",
            "Yunxi (男)": "zh-CN-YunxiNeural",
            "Xiaoyi (女)": "zh-CN-XiaoyiNeural",
            "Yunyang (男)": "zh-CN-YunyangNeural"
        }
    }
}
# ========== 音色配置（GPT-SoVITS 专用） ==========
VOICE_CONFIG = TTS_ENGINES["gpt-sovits"]["voices"]


# 非流式方式，gptsovits
def call_mcp_service(message: str) -> str:
    """调用 MCP HTTP 服务，返回文本回复"""
    try:
        print("怎么跑的是非流式？！我前端传的是流式的edge-tts啊？我运行了")
        resp = requests.post(MCP_HTTP_URL, json={"query": message}, timeout=60)
        resp.raise_for_status()
        return resp.json()["reply"]
    except Exception as e:
        return f"调用 MCP 服务失败：{str(e)}"

async def call_mcp_stream(message: str):
    import httpx
    print("跑的是流式的edge-tts啊？我运行了")
    async with httpx.AsyncClient(timeout=None) as client:
        async with client.stream("POST", MCP_HTTP_URL.replace("/chat", "/chat_stream"), json={"query": message}) as resp:
        # async with client.stream("POST", MCP_HTTP_URL_stream, json={"query": message}) as resp:
            
            async for chunk in resp.aiter_text():
                yield chunk


def call_gpt_sovits(text: str, voice_name: str) -> bytes | None:
    """调用 GPT-SoVITS API，返回 WAV 音频二进制数据"""
    # if not text.strip() or voice_name not in VOICE_CONFIG:
    #     print(f"❌ 文本为空或音色未配置")
    #     return None

    # config = VOICE_CONFIG[voice_name]
    # if not os.path.exists(config["ref_audio_path"]):
    #     print(f"❌ 参考音频不存在: {config['ref_audio_path']}")
    #     return None

# plan B: 直接在函数内获取配置，避免全局变量问题
    config = VOICE_CONFIG.get(voice_name)
    if not config:
        print(f"❌ GPT-SoVITS 音色未配置: {voice_name}")
        return None
    payload = {
        "text": text,
        "text_lang": "zh",
        "ref_audio_path": config["ref_audio_path"],
        "prompt_text": config.get("prompt_text", ""),
        "prompt_lang": config.get("prompt_lang", "zh"),
        "top_k": 15,
        "top_p": 1.0,
        "temperature": 1.0,
        "text_split_method": "cut5",
        "batch_size": 1,
        "speed_factor": 1.0,
        "streaming_mode": False,
        "media_type": "wav",
    }

    try:
        print(f"🚀 调用 GPT-SoVITS: {voice_name} | 文本长度: {len(text)}")
        resp = requests.post(GPT_SOVITS_URL, json=payload, timeout=120)
        resp.raise_for_status()
        return resp.content
    except Exception as e:
        print(f"❌ GPT-SoVITS API 调用失败: {str(e)}")
        return None

# ========== Edge TTS 示例函数 ==========


async def call_edge_tts(text: str, voice_name: str) -> bytes | None:
    try:
        import edge_tts
        import tempfile
        communicate = edge_tts.Communicate(text, voice_name)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
            tmp_path = tmp_file.name
        await communicate.save(tmp_path)
        with open(tmp_path, "rb") as f:
            audio_bytes = f.read()
        os.unlink(tmp_path)
        return audio_bytes
    except Exception as e:
        print(f"❌ Edge TTS 调用失败: {e}")
        return None

# ========== 统一的 TTS 分发器 ==========


async def generate_tts_audio(engine: str, text: str, voice_display_name: str) -> bytes | None:
    if engine not in TTS_ENGINES:
        print(f"⚠️ 未知引擎 {engine}，回退到 gpt-sovits")
        engine = "gpt-sovits"

    engine_conf = TTS_ENGINES[engine]
    handler = engine_conf["handler"]
    voices = engine_conf["voices"]
    voice_key = None
    print(f"🎤 引擎: {engine}, 显示音色: {voice_display_name}, 实际标识: {voice_key}")

    # 获取真正的音色标识
    if engine == "gpt-sovits":
        voice_key = voice_display_name  # 直接使用
    else:
        voice_key = voices.get(voice_display_name)
        if not voice_key:
            print(f"❌ Edge TTS 音色映射失败: {voice_display_name}")
            return None
    print(f"🎤 引擎: {engine}, 显示音色: {voice_display_name}, 实际标识: {voice_key}")

    if handler == "gpt_sovits":
        return call_gpt_sovits(text, voice_key)
    elif handler == "edge_tts":
        return await call_edge_tts(text, voice_key)
    else:
        return None
    


@app.get("/")
async def read_root(request: Request):
    """渲染主页"""
    return templates.TemplateResponse("index_Ver_4.html", {"request": request})


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("✅ 客户端已连接")

    # 初始化处理器
    tts_handler = StreamingTTSHandler(voice="zh-CN-XiaoxiaoNeural")

    # 定义发送回调函数 abandoned: 回调将二进制 b"__END__" 转换成了 JSON 文本消息 {"type": "audio_end"} 
    #   发送给前端。但前端并没有处理 audio_end 类型的事件，
    #   因此音频块一直累积在内存中，从未触发解码播放，最终连接关闭时数据丢失。
    # async def send_audio_chunk(chunk: bytes):
    #     if chunk == b"__END__":
    #         # 发送音频块结束标记
    #         await websocket.send_text(json.dumps({"type": "audio_end"}))
    #     else:
    #         # 发送音频数据块
    #         await websocket.send_bytes(chunk)
    async def send_audio_chunk(chunk: bytes):
    # 统一发送二进制数据，包括结束标记 b"__END__"
        await websocket.send_bytes(chunk)
        
    # 启动TTS工作协程
    tts_handler.start_worker(send_audio_chunk)

    try:
        while True:
            data = await websocket.receive_text()
            req = json.loads(data)
            user_message = req.get("message", "")
            voice_name = req.get("voice", "Roxy")
            tts_engine = req.get("engine", "gpt-sovits")  # 新增引擎字段

            # reply_text = call_mcp_service(user_message)

            if tts_engine == "edge-tts-streaming":
                # 流式模式：使用句子分块器

                await websocket.send_text(json.dumps({
                    "type": "text_start"
                }))

                divider = SentenceDivider()

                async for chunk in call_mcp_stream(user_message):
                    sentence = divider.add_token(chunk)

                    if sentence:
                        await websocket.send_text(json.dumps({
                            "type": "sentence",
                            "content": sentence
                        }))
                        tts_handler.add_sentence(sentence)

                remaining = divider.flush()
                if remaining:
                    await websocket.send_text(json.dumps({
                        "type": "sentence",
                        "content": remaining
                    }))
                    tts_handler.add_sentence(remaining)

                await tts_handler.sentence_queue.join()

                # ✅ 关键：告诉前端结束
                await websocket.send_text(json.dumps({
                    "type": "end"
                }))
            elif tts_engine == "edge-tts-nonestreaming":
                await websocket.send_text(json.dumps({
                    "type": "text_start"
                }))
                divider = SentenceDivider()
                full_text = "" 
                async for chunk in call_mcp_stream(user_message):
                    sentence = divider.add_token(chunk)
                    if sentence:
                        full_text += sentence
                        await websocket.send_text(json.dumps({
                            "type": "sentence",
                            "content": sentence
                        }))
                remaining = divider.flush()
                if remaining:
                    full_text += remaining
                    await websocket.send_text(json.dumps({
                        "type": "sentence",
                        "content": remaining
                    }))
                    # 合成完整音频
                    # voice_name 需映射到 edge-tts 内部名
                audio_bytes = await generate_tts_audio(tts_engine, full_text, voice_name)
                response = {
                    "type": "reply",
                    "text": full_text,
                    "audio": base64.b64encode(audio_bytes).decode("utf-8") if audio_bytes else None
                }
                await websocket.send_text(json.dumps(response))
                await websocket.send_text(json.dumps({
                    "type": "end"  
                }))
            else:
                reply_text = call_mcp_service(user_message)
                # 3. 非流式音频生成（保持原有逻辑）
                audio_bytes = await generate_tts_audio(tts_engine, reply_text, voice_name)

                response = {
                    "type": "reply",
                    "text": reply_text,
                    "audio": base64.b64encode(audio_bytes).decode("utf-8") if audio_bytes else None
                }
                await websocket.send_text(json.dumps(response))
    except WebSocketDisconnect:
        print("🔌 客户端断开连接")
    finally:
        await tts_handler.stop_worker()

if __name__ == "__main__":
    import uvicorn
    print("🚀 启动 FastAPI WebSocket 服务 (端口 8000)...")
    uvicorn.run(app, host="127.0.0.1", port=8000)