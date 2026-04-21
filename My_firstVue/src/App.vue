<!-- frontend/src/App.vue -->
<template>
  <div class="app-container">
    <!-- 左侧可折叠面板 -->
    <div class="left-panel" :class="{ collapsed: isPanelCollapsed }">
      <div class="panel-content">
        <!-- 折叠/展开按钮 -->
        <div class="collapse-toggle" @click="togglePanel">
          <svg viewBox="0 0 24 24" width="24" height="24" stroke="currentColor" stroke-width="2" fill="none">
            <polyline :points="isPanelCollapsed ? '9 18 15 12 9 6' : '15 18 9 12 15 6'"></polyline>
          </svg>
        </div>

        <!-- 面板头部按钮组 -->
        <div class="panel-header">
          <button class="icon-btn" @click="showSettings = true">
            <svg viewBox="0 0 24 24" width="20" height="20" stroke="currentColor" fill="none" stroke-width="2">
              <circle cx="12" cy="12" r="3"></circle>
              <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"></path>
            </svg>
          </button>
          <button class="icon-btn" @click="clearHistory">
            <svg viewBox="0 0 24 24" width="20" height="20" stroke="currentColor" fill="none" stroke-width="2">
              <circle cx="12" cy="12" r="10"></circle>
              <polyline points="12 6 12 12 16 14"></polyline>
            </svg>
          </button>
          <button class="icon-btn">
            <svg viewBox="0 0 24 24" width="20" height="20" stroke="currentColor" fill="none" stroke-width="2">
              <line x1="12" y1="5" x2="12" y2="19"></line>
              <line x1="5" y1="12" x2="19" y2="12"></line>
            </svg>
          </button>
        </div>

        <!-- 音色配置
        <div class="panel-section">
          <h3>🎛️ 音色配置</h3>
          <select v-model="selectedVoice" class="voice-select">
            <option>Roxy</option>
            <option>voice_1</option>
            <option>voice_2</option>
            <option>voice_3</option>
          </select>
        </div>
        <div class="panel-section">
    <h3>🔊 TTS 引擎</h3>
      <select v-model="ttsEngine" class="voice-select">
      <option value="gpt-sovits">GPT-SoVITS (本地)</option>
      <option value="edge-tts">Edge TTS (微软)</option>
      </select> -->

      
      <div class="panel-section">
    <h3>🔊 TTS 引擎</h3>
    <select v-model="ttsEngine" class="voice-select">
      <option value="gpt-sovits">GPT-SoVITS (本地)</option>
      <option value="edge-tts-streaming">Edge TTS (流式)</option>
      <option value="edge-tts-nonestreaming">Edgne TTS (非流式)</option>

    </select>
  </div>

  <div class="panel-section">
    <h3>🎛️ 音色配置</h3>
    <select v-model="selectedVoice" class="voice-select">
      <option v-for="voice in voiceOptions" :key="voice" :value="voice">
        {{ voice }}
      </option>
    </select>
  </div>
  



        <!-- MCP 工具能力展示 -->
        <div class="panel-section">
          <h3>🛠️ MCP 外部工具能力</h3>
          <div class="checkbox-group">
            <label><input type="checkbox" v-model="useWeather" disabled /> 🌤️ 允许查询实时天气</label>
            <label><input type="checkbox" v-model="useSearch" disabled /> 🌐 允许大模型联网搜索</label>
            <label><input type="checkbox" v-model="useCalc" disabled /> 🧮 允许调用本地计算器</label>
          </div>
        </div>

        <!-- 对话记录区域（使用类似气泡样式） -->
        <div class="panel-section chat-section">
          <h3>💬 对话记录</h3>
          <div class="chat-messages" ref="chatContainer">
            <div v-for="(msg, idx) in messages" :key="idx" :class="['message', msg.role]">
              <div class="avatar" v-if="msg.role === 'assistant'">
                <img src="E:\VscodeProject\Try_vue\My_firstVue\assets\Neuro-sama_V3_preview.png" alt="AI" />
                
                <!-- <img src="https://cdn-icons-png.flaticon.com/512/4712/4712035.png" alt="AI" /> -->
              </div>
              <div class="bubble">{{ msg.content }}</div>
            </div>
            <div v-if="isLoading" class="message assistant">
              <div class="avatar">
                <!-- <img src="https://cdn-icons-png.flaticon.com/512/4712/4712035.png" alt="AI" /> -->
                <img src="E:\VscodeProject\Try_vue\My_firstVue\assets\Neuro-sama_V3_preview.png" alt="AI" />
              </div>
              <div class="bubble typing">正在思考中...</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 主区域：Live2D 背景 + 底部控制栏 -->
    <div class="main-area" >
      <!-- Live2D 容器（全屏背景） -->
      <div class="live2d-wrapper" :style="{ backgroundImage: `url(${backgroundImage})` }">
        <!-- <iframe src="http://127.0.0.1:8000" title="Live2D Model" class="live2d-iframe"></iframe> -->
        <!-- 使用我们封装的组件 -->
        <Live2DView ref="live2dViewRef" />
        <!-- <div style="background-image: url('./assets/live2d-background.jpg')"></div> -->

        <!-- 字幕浮层（参考图中间的文字气泡） -->
        <div class="subtitle-overlay" v-if="lastAssistantMessage">
          <p>{{ lastAssistantMessage }}</p>
        </div>

        <!-- 重连按钮（参考图左上角的红色按钮） -->
        <div class="reconnect-btn" @click="connectWebSocket" v-if="!isConnected">
          点击重新连接
        </div>
      </div>

      <!-- 底部控制栏（玻璃态） -->
      <div class="bottom-bar">
        <div class="bottom-bar-inner">
          <!-- 状态标签 -->
          <div class="status-badge">
            <span>{{ isConnected ? '🟢 已连接' : '🔴 未连接' }}</span>
          </div>

          <!-- 输入区域 -->
          <div class="input-wrapper">
            <button class="attach-btn" title="附加文件">
              <svg viewBox="0 0 16 16" width="20" height="20" fill="currentColor">
                <path d="M4.5 3a2.5 2.5 0 0 1 5 0v9a1.5 1.5 0 0 1-3 0V5a.5.5 0 0 1 1 0v7a.5.5 0 0 0 1 0V3a1.5 1.5 0 1 0-3 0v9a2.5 2.5 0 0 0 5 0V5a.5.5 0 0 1 1 0v7a3.5 3.5 0 1 1-7 0z"/>
              </svg>
            </button>
            <input
              type="text"
              v-model="inputMessage"
              @keyup.enter="sendMessage"
              placeholder="输入您的消息..."
              :disabled="isLoading"
              class="message-input"
            />
            <button class="mic-btn" title="语音输入">
              <svg viewBox="0 0 16 16" width="20" height="20" fill="currentColor">
                <path d="M13 8c0 .564-.094 1.107-.266 1.613l-.814-.814A4 4 0 0 0 12 8V7a.5.5 0 0 1 1 0zm-5 4c.818 0 1.578-.245 2.212-.667l.718.719a5 5 0 0 1-2.43.923V15h3a.5.5 0 0 1 0 1h-7a.5.5 0 0 1 0-1h3v-2.025A5 5 0 0 1 3 8V7a.5.5 0 0 1 1 0v1a4 4 0 0 0 4 4m3-9v4.879L5.158 2.037A3.001 3.001 0 0 1 11 3"/>
                <path d="M9.486 10.607 5 6.12V8a3 3 0 0 0 4.486 2.607m-7.84-9.253 12 12 .708-.708-12-12z"/>
              </svg>
            </button>
            <button class="send-btn" @click="sendMessage" :disabled="isLoading || !inputMessage.trim()">
              <svg viewBox="0 0 24 24" width="20" height="20" stroke="currentColor" fill="none" stroke-width="2">
                <line x1="22" y1="2" x2="11" y2="13"></line>
                <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
              </svg>
            </button>
          </div>

          <!-- 右侧控制按钮（静音、举手等） -->
          <div class="action-buttons">
            <button class="action-btn" title="静音">
              <svg viewBox="0 0 16 16" width="20" height="20" fill="currentColor">
                <path d="M13 8c0 .564-.094 1.107-.266 1.613l-.814-.814A4 4 0 0 0 12 8V7a.5.5 0 0 1 1 0zm-5 4c.818 0 1.578-.245 2.212-.667l.718.719a5 5 0 0 1-2.43.923V15h3a.5.5 0 0 1 0 1h-7a.5.5 0 0 1 0-1h3v-2.025A5 5 0 0 1 3 8V7a.5.5 0 0 1 1 0v1a4 4 0 0 0 4 4m3-9v4.879L5.158 2.037A3.001 3.001 0 0 1 11 3"/>
                <path d="M9.486 10.607 5 6.12V8a3 3 0 0 0 4.486 2.607m-7.84-9.253 12 12 .708-.708-12-12z"/>
              </svg>
            </button>
            <button class="action-btn" title="举手">
              <svg viewBox="0 0 512 512" width="20" height="20" fill="currentColor">
                <path d="M82.42 209.08c15.06-6.62 32.38 1.31 38.5 17.62L156 312h11.27V80c0-17.6 13.3-32 29.55-32 16.26 0 29.55 14.4 29.55 32v151.75l14.78.25V32c0-17.6 13.3-32 29.55-32 16.3 0 29.55 14.4 29.55 32v199.75L315 232V64c0-17.6 13.3-32 29.55-32 16.26 0 29.55 14.4 29.55 32v183.75l14.78.25V128c0-17.6 13.3-32 29.55-32C434.7 96 448 110.4 448 128v216c0 75.8-37.13 168-169 168-40.8 0-79.42-7-100.66-21a121.41 121.41 0 0 1-33.72-33.31 138 138 0 0 1-16-31.78L66.16 250.77c-6.11-16.31 1.2-35.06 16.26-41.69z"/>
              </svg>
            </button>
          </div>

          <!-- 音频播放器（隐藏，自动播放） -->
          <audio ref="audioPlayer" controls style="display: none;"></audio>
        </div>
      </div>
    </div>

    <!-- 设置抽屉（简单示例，可后续扩展） -->
    <div class="settings-drawer" v-if="showSettings" @click.self="showSettings = false">
      <div class="drawer-content">
        <div class="drawer-header">
          <h2>设置</h2>
          <button @click="showSettings = false" class="close-btn">✕</button>
        </div>
        <div class="drawer-body">
          <p>这里可以放更多设置项...</p>
        </div>
      </div>
    </div>
</div>
</template>

<script setup>
import { ref, onMounted, nextTick, watch, computed } from 'vue'

// import { useStreamingAudio } from './composables/useStreamingAudio'  // 👈 正确导入
import Live2DView from './components/Live2DView.vue'; // 如果你单独拆分了组件
import { useStreamingAudio } from './composables/useStreamingAudio';

import backgroundImage from 'E:\\VscodeProject\\Try_vue\\My_firstVue\\assets\\live2d-background.png'
// 状态
const selectedVoice = ref('Roxy')
const useWeather = ref(true)
const useSearch = ref(false)
const useCalc = ref(true)

const inputMessage = ref('')
const messages = ref([])
const isLoading = ref(false)
const isConnected = ref(false)

const audioPlayer = ref(null)
const chatContainer = ref(null)
const isPanelCollapsed = ref(false)
const showSettings = ref(false)

// 新增响应式变量
const ttsEngine = ref('gpt-sovits')
const voiceOptions = ref([])
// 定义引擎对应的音色列表
const voiceMap = {
  'gpt-sovits': ['Roxy', 'voice_1', 'voice_2', 'voice_3'],
  'edge-tts-streaming': ['Xiaoxiao (女)', 'Yunxi (男)', 'Xiaoyi (女)', 'Yunyang (男)'],
  'edge-tts-nonestreaming': ['Xiaoxiao (女)', 'Yunxi (男)', 'Xiaoyi (女)', 'Yunyang (男)']
}
// live2d响应式变量
const live2dViewRef = ref(null); // 获取组件实例的引用

// --- 集成你的音频处理逻辑 ---
const { volume, handleAudioChunk, initAudio } = useStreamingAudio()

let socket = null

// 最后一条助手消息用于字幕显示
const lastAssistantMessage = computed(() => {
  const assistantMsgs = messages.value.filter(m => m.role === 'assistant')
  return assistantMsgs.length > 0 ? assistantMsgs[assistantMsgs.length - 1].content : ''
})

const connectWebSocket = () => {
  socket = new WebSocket('ws://localhost:8000/ws')

  socket.onopen = () => {
    console.log('✅ WebSocket 已连接')
    isConnected.value = true
  }
// onmessage_version1:
  // socket.onmessage = (event) => {
  //   try {
  //     const data = JSON.parse(event.data)
  //     if (data.type === 'reply') {
  //       messages.value.push({ role: 'assistant', content: data.text })
  //       if (data.audio) {
  //         const blob = base64ToBlob(data.audio, 'audio/wav')
  //         const url = URL.createObjectURL(blob)
  //         audioPlayer.value.src = url
  //         audioPlayer.value.load()
  //         audioPlayer.value.play().catch(e => console.warn('自动播放被阻止，点击播放器即可'))
  //       }
  //     }
  //   } catch (e) {
  //     console.error('解析 WebSocket 消息失败', e)
  //   } finally {
  //     isLoading.value = false
  //     scrollToBottom()
  //   }
  // }

// onmessage_version2:
// 二进制流无法直接通过 JSON 解析，所以后端需要区分文本消息和音频数据，前端也要相应处理。以下是一个示例实现：
//   socket.onmessage = (event) => {
//   const data = JSON.parse(event.data)

//   if (data.type === 'reply') {
//     // 非流式（GPT-SoVITS）
//     messages.value.push({ role: 'assistant', content: data.text })
//     if (data.audio) {
//       const blob = base64ToBlob(data.audio, 'audio/wav')
//       const url = URL.createObjectURL(blob)
//       audioPlayer.value.src = url
//       audioPlayer.value.play()
//     }
//   } 
//   else if (data.type === 'text_start') {
//     // 流式开始
//     messages.value.push({ role: 'assistant', content: '' }) // 占位
//   } 
//   else if (data.type === 'sentence') {
//     // 流式打字效果（实时追加）
//     const lastMsg = messages.value[messages.value.length - 1]
//     if (lastMsg && lastMsg.role === 'assistant') {
//       lastMsg.content += data.content
//       scrollToBottom()
//     }
//   } 
//   else if (data.type === 'audio_end') {
//     // 流式音频结束（可在此触发一次性播放）
//     isLoading.value = false
//   }

//   scrollToBottom()
// }

// onmessage_version3:
socket.onmessage = async (event) => {

  // ✅ 如果是二进制（音频chunk）abandoned，分块解码不可取
  // if (event.data instanceof Blob) {
  //   const arrayBuffer = await event.data.arrayBuffer()
  //   playAudioChunk(arrayBuffer)  // 👈 关键
  //   return
  // }
  if (event.data instanceof Blob) {
    const arrayBuffer = await event.data.arrayBuffer()
    // 将 Blob 转为 Uint8Array 传给处理函数
    const chunk = new Uint8Array(arrayBuffer)
    // 检查是否为 "__END__" 字符串的 UTF-8 字节
    const endMarker = new TextEncoder().encode('__END__')
    if (chunk.length === endMarker.length && chunk.every((v, i) => v === endMarker[i])) {
      handleAudioChunk('__END__')
    } else {
      handleAudioChunk(chunk)
    }
    return
  }


  const data = JSON.parse(event.data)

  if (data.type === 'text_start') {
    // 移除加载提示，准备接收文本,防止二次出现bot头像
    isLoading.value = false
    messages.value.push({ role: 'assistant', content: '' })
  } 
  else if (data.type === 'sentence') {
    const lastMsg = messages.value[messages.value.length - 1]
    if (lastMsg && lastMsg.role === 'assistant') {
      lastMsg.content += data.content
    }else {
      // 万一没有占位消息，就新建一个
      messages.value.push({ role: 'assistant', content: data.content })
    }

  } 
  else if (data.type === 'end') {
    isLoading.value = false   // ✅ 修复卡死
    // 可选：如果最后一条消息为空（模型没输出任何内容），则删除
    const lastMsg = messages.value[messages.value.length - 1]
    if (lastMsg && lastMsg.role === 'assistant' && lastMsg.content === '') {
      messages.value.pop()
    }
  }
  else if (data.type === 'reply') {
  // 非流式音频回复
  if (data.audio) {
    const blob = base64ToBlob(data.audio, 'audio/mp3')
    const url = URL.createObjectURL(blob)
    audioPlayer.value.src = url
    audioPlayer.value.play()
  }
  isLoading.value = false
}
}


  socket.onclose = () => {
    console.log('🔌 WebSocket 已断开，3秒后尝试重连...')
    isConnected.value = false
    setTimeout(connectWebSocket, 3000)
  }

  socket.onerror = (err) => {
    console.error('❌ WebSocket 错误', err)
    isConnected.value = false
  }
}

const base64ToBlob = (base64, mimeType) => {
  const byteCharacters = atob(base64)
  const byteNumbers = new Array(byteCharacters.length)
  for (let i = 0; i < byteCharacters.length; i++) {
    byteNumbers[i] = byteCharacters.charCodeAt(i)
  }
  const byteArray = new Uint8Array(byteNumbers)
  return new Blob([byteArray], { type: mimeType })
}

const sendMessage = () => {
  const msg = inputMessage.value.trim()
  if (!msg || isLoading.value) return

  messages.value.push({ role: 'user', content: msg })
  inputMessage.value = ''
  isLoading.value = true
  scrollToBottom()

  if (socket && socket.readyState === WebSocket.OPEN) {
    socket.send(JSON.stringify({
      message: msg,
      voice: selectedVoice.value,
      engine: ttsEngine.value
    }))
  } else {
    alert('WebSocket 未连接，请稍后重试')
    isLoading.value = false
  }
}

const clearHistory = () => {
  messages.value = []
}

const togglePanel = () => {
  isPanelCollapsed.value = !isPanelCollapsed.value
}

const scrollToBottom = async () => {
  await nextTick()
  if (chatContainer.value) {
    chatContainer.value.scrollTop = chatContainer.value.scrollHeight
  }
}

watch(messages, () => scrollToBottom(), { deep: true })

onMounted(() => {
  connectWebSocket()
})
// 监听引擎切换，更新音色选项并设置默认值
watch(ttsEngine, (newEngine) => {
  voiceOptions.value = voiceMap[newEngine] || []
  if (voiceOptions.value.length > 0) {
    selectedVoice.value = voiceOptions.value[0]
  }
}, { immediate: true })


// abandoned: 放弃这些细致入微的模块，嘴型控制都不要了
// 监听音量变化，驱动 Live2D 嘴型
// 假设你的 useStreamingAudio 返回的 volume 是一个 ref，范围在 0-1
watch(volume, (newVolume) => {
  // 当音量变化时，调用 Live2DView 组件暴露的 setMouthOpen 方法
  live2dViewRef.value?.setMouthOpen(newVolume);
  console.log('当前音量:', newVolume);
});
console.log('当前音量:', volume.value);
// abandoned: 放弃这些细致入微的模块，嘴型控制都不要了

</script>

<style scoped>
* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

body {
  font-family: 'Inter', system-ui, -apple-system, sans-serif;
  background: #18181b;
  color: #fff;
}

.app-container {
  display: flex;
  width: 100vw;
  height: 100vh;
  overflow: hidden;
  position: relative;
}

/* ---------- 左侧面板 ---------- */
.left-panel {
  width: 440px;
  height: 100vh;
  background: #27272a;
  border-right: 1px solid rgba(255, 255, 255, 0.08);
  transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  z-index: 10;
  flex-shrink: 0;
}

.left-panel.collapsed {
  transform: translateX(-440px);
}

.panel-content {
  height: 100%;
  overflow-y: auto;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* 折叠按钮 */
.collapse-toggle {
  position: absolute;
  right: -24px;
  top: 0;
  width: 24px;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: rgba(255, 255, 255, 0.6);
  background: transparent;
  transition: color 0.2s;
}
.collapse-toggle:hover {
  color: #fff;
}

.panel-header {
  display: flex;
  gap: 8px;
  margin-bottom: 8px;
}

.icon-btn {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  background: #3f3f46;
  border: none;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background 0.2s;
}
.icon-btn:hover {
  background: #52525b;
}

.panel-section {
  background: #18181b;
  border-radius: 12px;
  padding: 16px;
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.panel-section h3 {
  font-size: 1rem;
  font-weight: 500;
  margin-bottom: 12px;
  color: #a1a1aa;
}

.voice-select {
  width: 100%;
  padding: 10px 12px;
  background: #3f3f46;
  border: 1px solid #52525b;
  border-radius: 8px;
  color: #fff;
  font-size: 0.9rem;
}

.checkbox-group {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.checkbox-group label {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #d4d4d8;
  font-size: 0.9rem;
}

.chat-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 300px;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding-right: 4px;
}

.message {
  display: flex;
  gap: 12px;
}
.message.user {
  justify-content: flex-end;
}
.message.user .bubble {
  background: #3b82f6;
  color: white;
  border-radius: 18px 18px 4px 18px;
}
.message.assistant .bubble {
  background: #3f3f46;
  color: #e4e4e7;
  border-radius: 18px 18px 18px 4px;
}
.avatar {
  width: 32px;
  height: 32px;
  flex-shrink: 0;
}
.avatar img {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  object-fit: cover;
}
.bubble {
  padding: 10px 14px;
  max-width: 80%;
  word-break: break-word;
  font-size: 0.9rem;
  line-height: 1.4;
}
.typing {
  opacity: 0.7;
  font-style: italic;
}

/* ---------- 主区域 ---------- */
.main-area {
  flex: 1;
  height: 100vh;
  display: flex;
  flex-direction: column;
  position: relative;
  background: #18181b;
}

.live2d-wrapper {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-size: cover;
  background-position: center;
}

.live2d-iframe {
  width: 100%;
  height: 100%;
  border: none;
  object-fit: cover;
}

.subtitle-overlay {
  position: absolute;
  bottom: 140px;
  left: 50%;
  transform: translateX(-50%);
  background: rgba(0, 0, 0, 0.7);
  padding: 16px 32px;
  border-radius: 16px;
  max-width: 60%;
  z-index: 5;
}
.subtitle-overlay p {
  color: #fff;
  font-size: 1.4rem;
  text-align: center;
  white-space: pre-wrap;
}

.reconnect-btn {
  position: absolute;
  top: 20px;
  left: 20px;
  background: #ef4444;
  color: white;
  padding: 8px 16px;
  border-radius: 20px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  z-index: 10;
  transition: opacity 0.2s;
}
.reconnect-btn:hover {
  opacity: 0.8;
}

/* ---------- 底部控制栏 ---------- */
.bottom-bar {
  height: 100px;
  background: #27272a;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  padding: 0 20px;
  display: flex;
  align-items: center;
  z-index: 10;
}

.bottom-bar-inner {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 16px;
}

.status-badge {
  background: #3f3f46;
  padding: 6px 14px;
  border-radius: 20px;
  font-size: 0.8rem;
  color: #a1a1aa;
}

.input-wrapper {
  flex: 1;
  display: flex;
  align-items: center;
  background: #3f3f46;
  border-radius: 30px;
  padding: 0 8px;
  height: 56px;
}

.attach-btn, .mic-btn, .send-btn {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: transparent;
  border: none;
  color: #a1a1aa;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background 0.2s, color 0.2s;
}
.attach-btn:hover, .mic-btn:hover, .send-btn:hover {
  background: #52525b;
  color: #fff;
}

.message-input {
  flex: 1;
  background: transparent;
  border: none;
  padding: 0 12px;
  font-size: 1rem;
  color: #fff;
  outline: none;
}
.message-input::placeholder {
  color: #71717a;
}

.action-buttons {
  display: flex;
  gap: 8px;
}

.action-btn {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  background: #ef4444;
  border: none;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background 0.2s;
}
.action-btn:last-child {
  background: #eab308;
}
.action-btn:hover {
  filter: brightness(110%);
}

/* ---------- 设置抽屉 ---------- */
.settings-drawer {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  background: rgba(0, 0, 0, 0.5);
  z-index: 100;
  display: flex;
  justify-content: flex-end;
}

.drawer-content {
  width: 440px;
  height: 100%;
  background: #18181b;
  border-left: 1px solid rgba(255, 255, 255, 0.08);
  display: flex;
  flex-direction: column;
  animation: slideIn 0.2s ease;
}

@keyframes slideIn {
  from { transform: translateX(100%); }
  to { transform: translateX(0); }
}

.drawer-header {
  padding: 24px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.drawer-header h2 {
  font-size: 1.2rem;
  font-weight: 600;
}
.close-btn {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: transparent;
  border: none;
  color: #fff;
  font-size: 20px;
  cursor: pointer;
}
.close-btn:hover {
  background: #3f3f46;
}

.drawer-body {
  padding: 24px;
  color: #a1a1aa;
}
</style>