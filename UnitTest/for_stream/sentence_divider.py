# backend/sentence_divider.py
import re
import asyncio

class SentenceDivider:
    def __init__(self):
        self.buffer = ""
        # 用于分割句子的标点
        self.punctuation = re.compile(r'[。！？；!?;.,，]')
    
    def add_token(self, token: str) -> str | None:
        """添加一个新的token，如果形成完整句子则返回，否则返回None"""
        self.buffer += token
        
        # 查找第一个标点的位置
        match = self.punctuation.search(self.buffer)
        if match:
            end_idx = match.end()
            # 提取完整的句子
            sentence = self.buffer[:end_idx]
            # 保留剩余部分
            self.buffer = self.buffer[end_idx:]
            return sentence.strip()
        return None
    
    def flush(self) -> str | None:
        """强制输出缓冲区剩余内容（用于对话结束时）"""
        if self.buffer.strip():
            sentence = self.buffer
            self.buffer = ""
            return sentence
        return None