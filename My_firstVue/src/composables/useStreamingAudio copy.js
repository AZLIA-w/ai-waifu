// composables/useStreamingAudio.js
import { ref } from 'vue'

export function useStreamingAudio() {
  const audioContext = ref(null)
  const volume = ref(0)
  const isPlaying = ref(false)
  
 // dealwith tts not working - 累积当前句子音频数据
  let audioChunks = []
  let isAccumulating = false

  // 初始化音频上下文
  const initAudio = async () => {
    audioContext.value = new (window.AudioContext || window.webkitAudioContext)()
  }
  
  // 播放音频块
  const playAudioChunk = async (chunk) => {
    if (!audioContext.value) await initAudio()
    
    // 解码音频数据
    const audioBuffer = await audioContext.value.decodeAudioData(chunk.buffer)
    
    // 创建音频源
    const source = audioContext.value.createBufferSource()
    source.buffer = audioBuffer
    
    // 创建分析器节点用于计算音量
    const analyser = audioContext.value.createAnalyser()
    analyser.fftSize = 256
    const dataArray = new Uint8Array(analyser.frequencyBinCount)
    
    // 连接节点
    source.connect(analyser)
    analyser.connect(audioContext.value.destination)
    
    // 开始播放
    source.start()
    isPlaying.value = true
    
    // 实时计算音量
    const updateVolume = () => {
      analyser.getByteFrequencyData(dataArray)
      // 计算平均音量
      const sum = dataArray.reduce((a, b) => a + b, 0)
      volume.value = sum / dataArray.length / 255 // 归一化到 0-1
      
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
    playAudioChunk,
    initAudio
  }
}