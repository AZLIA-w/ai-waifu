// composables/useStreamingAudio.js
  // dealwith tts not working：累积当前句子音频数据，等到句子结束后再播放，避免每个chunk都触发一次播放导致的卡顿和音频重叠问题。

import { ref } from 'vue'

export function useStreamingAudio() {
  const audioContext = ref(null)
  const volume = ref(0)
  const isPlaying = ref(false)
  
  // dealwith tts not working：累积当前句子音频数据
  let audioChunks = []
  let isAccumulating = false

  // dealwith tts not working：如果每个 chunk 都立即播放，
  // 可能会导致音频重叠，实现一个队列，先进先出
  let pendingBuffers = []; // 待播放的 AudioBuffer 队列


  const initAudio = async () => {
    audioContext.value = new (window.AudioContext || window.webkitAudioContext)()
  }

  // 处理接收到的音频块
  const handleAudioChunk = async (chunk) => {
    if (!audioContext.value) await initAudio()
    
    // 如果收到结束标记，解码并播放整个累积的音频
    if (chunk === '__END__') {
      if (audioChunks.length === 0) return
      
      const fullBlob = new Blob(audioChunks, { type: 'audio/mp3' })
      const arrayBuffer = await fullBlob.arrayBuffer()
      
      try {
        const audioBuffer = await audioContext.value.decodeAudioData(arrayBuffer)
        playBuffer(audioBuffer)
      } catch (e) {
        console.error('音频解码失败:', e)
      }
      
      // 重置累积数组
      audioChunks = []
      isAccumulating = false
    } else {
      // 累积数据块
      audioChunks.push(chunk)
      isAccumulating = true
    }
  }

  // 播放解码后的 AudioBuffer
  const playBuffer = (audioBuffer) => {
    const ctx = audioContext.value
    const source = ctx.createBufferSource()
    source.buffer = audioBuffer
    
    // 创建分析器用于计算音量
    const analyser = ctx.createAnalyser()
    analyser.fftSize = 256
    const dataArray = new Uint8Array(analyser.frequencyBinCount)
    
    source.connect(analyser)
    analyser.connect(ctx.destination)
    
    source.start()
    isPlaying.value = true
    
    const updateVolume = () => {
      analyser.getByteFrequencyData(dataArray)
      const sum = dataArray.reduce((a, b) => a + b, 0)
      volume.value = sum / dataArray.length / 255
      
      if (isPlaying.value) {
        requestAnimationFrame(updateVolume)
      }
    }
    updateVolume()
    
    source.onended = () => {
      isPlaying.value = false
      volume.value = 0
    }
  }

  return {
    volume,
    handleAudioChunk,   // 替代 playAudioChunk
    initAudio
  }
}