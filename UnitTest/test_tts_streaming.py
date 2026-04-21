import asyncio
import websockets
from for_stream.tts_streaming import StreamingTTSHandler

# 要测试的文本（可自由修改）
TEST_TEXT = "大家好！这是一个测试文本，用于验证 TTS 流式合成的功能。我们将把这段文本分成多个句子，逐个发送到 TTS 处理器，并通过 WebSocket 接收生成的音频流。希望这个测试能够顺利完成！"

async def tts_server(websocket):
    print("✅ 测试客户端已连接")
    
    # 定义发送回调：将音频块通过 WebSocket 发送
    async def send_chunk(chunk: bytes):
        await websocket.send(chunk)
    
    # 初始化 TTS 处理器
    tts_handler = StreamingTTSHandler(voice="zh-CN-XiaoxiaoNeural")
    tts_handler.start_worker(send_chunk)
    
    # 将测试文本切分成句子并添加（模拟真实分句）
    # 此处简单按标点切分，你也可以使用 SentenceDivider
    import re
    sentences = re.split(r'(?<=[。！？])', TEST_TEXT)
    for sent in sentences:
        sent = sent.strip()
        if sent:
            print(f"📝 添加句子: {sent}")
            tts_handler.add_sentence(sent)
            await asyncio.sleep(0.2)  # 模拟流式间隔
    
    # 等待所有句子处理完毕
    await tts_handler.sentence_queue.join()
    # 停止 worker
    await tts_handler.stop_worker()
    
    # 等待一小段时间确保结束标记发送完毕
    await asyncio.sleep(1)
    print("✅ 测试音频流发送完成")
    await websocket.close()

async def main():
    async with websockets.serve(tts_server, "localhost", 8765):
        print("🚀 测试 WebSocket 服务启动在 ws://localhost:8765")
        await asyncio.Future()  # 永久运行

if __name__ == "__main__":
    asyncio.run(main())