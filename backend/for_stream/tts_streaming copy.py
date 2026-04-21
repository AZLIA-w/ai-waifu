# backend/tts_streaming.py
import asyncio
import edge_tts
import tempfile
import os
from typing import Callable, Awaitable

from numpy import rint

class StreamingTTSHandler:
    def __init__(self, voice: str = "zh-CN-XiaoxiaoNeural"):
        self.voice = voice
        self.sentence_queue = asyncio.Queue()
        self.send_chunk_callback: Callable[[bytes], Awaitable[None]] | None = None
        self.is_running = False

    async def _tts_worker(self):
        """后台工作协程，处理队列中的句子"""
        self.is_running = True
        print("🎙️ TTS 工作协程已启动")
        
        while self.is_running:
            sentence = None
            try:
                # step1:从队列获取句子，使用超时机制，避免永久阻塞
                sentence = await asyncio.wait_for(
                    self.sentence_queue.get(), 
                    timeout=0.5
                )
            except asyncio.TimeoutError:
                continue  # 超时后继续等待新句子
            except Exception as e:
                print(f"❌ 获取句子出错: {e}")
                continue
            # step2:结束信号处理
            if sentence is None:
                self.sentence_queue.task_done()
                break
            # step3:类型校验
            if not isinstance(sentence, str):
                print(f"❌ 句子类型错误: {type(sentence)}，以跳过")
                self.sentence_queue.task_done()
                continue

            # step4: 过滤无效文本，tts合成失败
            sentence = sentence.strip()
            # 移除所有空白字符后判断是否为空
            if not sentence or not sentence.strip():                    
                print(f"⏭️ 跳过空白句子")
                self.sentence_queue.task_done()
                continue
            # step5: 生成音频并分块发送   
            try: 
                print(f"🔊 正在合成: {sentence[:30]}...")
                
                # 调用 edge-tts 生成音频
                communicate = edge_tts.Communicate(sentence, self.voice)
                
                # 将音频数据保存到临时文件
                with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
                    tmp_path = tmp.name
                
                await communicate.save(tmp_path)
                
                # 读取音频文件并分块发送
                with open(tmp_path, "rb") as f:
                    audio_data = f.read()
                
                # 分块发送（例如每块4KB），模拟流式传输
                chunk_size = 4096
                for i in range(0, len(audio_data), chunk_size):
                    chunk = audio_data[i:i+chunk_size]
                    if self.send_chunk_callback:
                        await self.send_chunk_callback(chunk)
                    await asyncio.sleep(0.01)  # 微小延迟，避免网络拥塞
                
                # 发送结束标记
                if self.send_chunk_callback:
                    await self.send_chunk_callback(b"__END__")
                
                os.unlink(tmp_path)
                self.sentence_queue.task_done()
            except Exception as e:
                print(f"❌ TTS 处理出错: {e}")
            finally:
                # 确保无论成功与否都标记完成
                self.sentence_queue.task_done()
    def start_worker(self, send_callback: Callable[[bytes], Awaitable[None]]):
        """启动后台工作协程"""
        self.send_chunk_callback = send_callback
        asyncio.create_task(self._tts_worker())
    
    def add_sentence(self, sentence: str):
        """向队列添加一个句子"""
        if sentence:
            self.sentence_queue.put_nowait(sentence)
    
    async def stop_worker(self):
        """停止工作协程"""
        # 处理剩余内容
        remaining = self.sentence_queue.get_nowait() if not self.sentence_queue.empty() else None
        
        self.is_running = False
        await self.sentence_queue.put(None)  # 发送结束信号