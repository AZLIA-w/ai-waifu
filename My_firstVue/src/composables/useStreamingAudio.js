import { ref } from 'vue'

export function useStreamingAudio() {
  const audioContext = ref(null)
  const volume = ref(0)
  const isPlaying = ref(false)
  
  // 累积当前句子的音频二进制块
  let audioChunks = []
  
  // 播放队列：存放已解码待播放的 AudioBuffer
  let pendingBuffers = []
  
  // 初始化音频上下文（需用户手势触发）
  const initAudio = async () => {
    if (!audioContext.value) {
      audioContext.value = new (window.AudioContext || window.webkitAudioContext)()
    }
    if (audioContext.value.state === 'suspended') {
      await audioContext.value.resume()
    }
  }

  // 播放队列中的下一个音频
  const playNext = () => {
    if (pendingBuffers.length === 0) {
      isPlaying.value = false
      return
    }
    isPlaying.value = true
    const buffer = pendingBuffers.shift()
    const ctx = audioContext.value
    const source = ctx.createBufferSource()
    source.buffer = buffer
    
    // 音量分析器
    const analyser = ctx.createAnalyser()
    analyser.fftSize = 256
    const dataArray = new Uint8Array(analyser.frequencyBinCount)
    source.connect(analyser)
    analyser.connect(ctx.destination)
    
    source.start()
    
    // 音量更新循环
    const updateVolume = () => {
      if (!isPlaying.value) return
      analyser.getByteFrequencyData(dataArray)
      const sum = dataArray.reduce((a, b) => a + b, 0);
      let raw = sum/ dataArray.length / 255;
      // 1. 非线性放大，让中小音量更明显
      raw = Math.pow(raw, 0.7) 
      if (!updateVolume.smoothVolume) updateVolume.smoothVolume = 0
      updateVolume.smoothVolume += (raw - updateVolume.smoothVolume) * 0.2 // 平滑过渡
      volume.value = updateVolume.smoothVolume
      requestAnimationFrame(updateVolume)
    }
    updateVolume()
    
    source.onended = () => {
      // 当前音频播放完毕，继续播下一个
      playNext()
    }
  }

  // 处理接收到的音频数据块
  const handleAudioChunk = async (chunk) => {
    await initAudio()
    
    // 检查是否为结束标记
    if (chunk === '__END__') {
      if (audioChunks.length === 0) return
      
      // 拼接完整 MP3 文件
      const fullBlob = new Blob(audioChunks, { type: 'audio/mp3' })
      const arrayBuffer = await fullBlob.arrayBuffer()
      
      try {
        const audioBuffer = await audioContext.value.decodeAudioData(arrayBuffer)
        // 将解码后的 AudioBuffer 加入播放队列
        pendingBuffers.push(audioBuffer)
        // 如果当前没有正在播放的音频，启动播放
        if (!isPlaying.value) {
          playNext()
        }
      } catch (e) {
        console.error('音频解码失败:', e)
      }
      
      // 重置当前句子的累积数组
      audioChunks = []
    } else {
      // 正常累积数据块
      audioChunks.push(chunk)
    }
  }

  return {
    volume,
    handleAudioChunk,
    initAudio
  }
}