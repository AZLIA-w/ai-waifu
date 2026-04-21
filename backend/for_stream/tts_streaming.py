# backend/for_stream/tts_streaming.py
import asyncio
import edge_tts
import tempfile
import os
from typing import Callable, Awaitable

class StreamingTTSHandler:
    def __init__(self, voice: str = "zh-CN-XiaoxiaoNeural"):
        self.voice = voice
        self.sentence_queue = asyncio.Queue()
        self.send_chunk_callback: Callable[[bytes], Awaitable[None]] | None = None
        self.is_running = False

    async def _tts_worker(self):
        self.is_running = True
        print("🎙️ TTS 工作协程已启动")
        
        while self.is_running:
            # 1. 安全地从队列获取句子
            try:
                sentence = await asyncio.wait_for(
                    self.sentence_queue.get(),
                    timeout=0.5
                )
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                print(f"❌ 队列获取异常: {e}")
                continue

            # 2. 处理句子（确保无论发生什么，最后都会调用 task_done）
            try:
                if sentence is None:      # 结束信号
                    print("🎙️ 收到结束信号，退出工作协程")
                    break

                # 类型校验
                if not isinstance(sentence, str):
                    print(f"⚠️ 收到非字符串对象: {type(sentence)}，已跳过")
                    continue

                sentence = sentence.strip()
                if not sentence:
                    print("⏭️ 跳过空白句子")
                    continue
                if len(sentence) < 2:
                    print(f"⏭️ 跳过过短句子: '{sentence}'")
                    continue

                # 执行合成与发送
                await self._synthesize_and_send(sentence)

            except Exception as e:
                print(f"❌ TTS 处理出错: {e}")
            finally:
                self.sentence_queue.task_done()   # 👈 唯一调用点

        # 清理队列（防止残留）
        while not self.sentence_queue.empty():
            try:
                self.sentence_queue.get_nowait()
                self.sentence_queue.task_done()
            except asyncio.QueueEmpty:
                break
        print("🎙️ TTS 工作协程已停止")

    async def _synthesize_and_send(self, text: str):
        """实际合成并发送音频块"""
        print(f"🔊 正在合成: {text[:30]}...")
        communicate = edge_tts.Communicate(text, self.voice)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
            tmp_path = tmp.name
        await communicate.save(tmp_path)

        with open(tmp_path, "rb") as f:
            audio_data = f.read()

        chunk_size = 4096
        for i in range(0, len(audio_data), chunk_size):
            chunk = audio_data[i:i+chunk_size]
            if self.send_chunk_callback:
                await self.send_chunk_callback(chunk)
            await asyncio.sleep(0.01)
        if self.send_chunk_callback:
            await self.send_chunk_callback(b"__END__")

        os.unlink(tmp_path)

    def start_worker(self, send_callback: Callable[[bytes], Awaitable[None]]):
        self.send_chunk_callback = send_callback
        asyncio.create_task(self._tts_worker())

    def add_sentence(self, sentence: str):
        if sentence:
            self.sentence_queue.put_nowait(sentence)

    async def stop_worker(self):
        self.is_running = False
        await self.sentence_queue.put(None)   # 发送结束信号