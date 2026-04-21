<!-- src/components/Live2DView.vue -->
<template>
  <div class="live2d-container">
    <!-- Pixi.js 应用将挂载到这个 canvas 上 -->
    <canvas ref="liveCanvas"></canvas>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, defineExpose } from 'vue'
import * as PIXI from 'pixi.js'
// 根据你的模型版本选择正确的导入路径。通常 Cubism 4 模型用 'pixi-live2d-display/cubism4'
import { Live2DModel, InternalModel } from 'pixi-live2d-display/cubism4';

// 为了 pixi-live2d-display 库能内部调用，将 PIXI 挂载到全局 window 对象
window.PIXI = PIXI;

const liveCanvas = ref(null);
let pixiApp = null;
let live2dModel = null;

// 模型参数常量
const PARAM_MOUTH_OPEN_Y = 'ParamMouthOpenY'; // 控制嘴巴张开程度的参数ID

// 加载并初始化 Live2D 模型
onMounted(async () => {
  // 1. 创建 PixiJS 应用
  pixiApp = new PIXI.Application({
    view: liveCanvas.value,
    autoStart: true,
    resizeTo: liveCanvas.value.parentElement, // 自适应容器大小
    backgroundAlpha: 0, // 透明背景，让 Live2D 完美融入你的页面
    antialias: true,
  });

  try {
    // 2. 加载模型。路径指向 public 目录下的模型文件[reference:6]
    //    确保路径正确，例如 '/models/Hiyori/Hiyori.model3.json'
    live2dModel = await Live2DModel.from('/live2d-models/Roxy/Roxy_V1.model3.json');
    
    // 3. 将模型添加到舞台
    pixiApp.stage.addChild(live2dModel);

    // 4. 进行一些基本配置
    //    模型通常很大，需要按比例缩小，请根据你的模型调整
    live2dModel.scale.set(0.3); 
    //    将模型居中，根据模型实际尺寸调整 x, y 值
    live2dModel.x = pixiApp.view.width / 3.5;
    // live2dModel.y = pixiApp.view.height / 1.5;

    // (可选) 可以在这里配置自动眨眼、呼吸等效果
    // 参考: https://github.com/guansss/pixi-live2d-display

  } catch (error) {
    console.error('Live2D 模型加载失败:', error);
  }
});

// 组件卸载时，销毁实例释放资源
onBeforeUnmount(() => {
  live2dModel?.destroy();
  pixiApp?.destroy();
});

// 暴露一个方法，用于从外部（如 App.vue）更新嘴型参数
const setMouthOpen = (value) => {
  if (live2dModel) {
    // value 的范围通常在 0.0 (闭嘴) 到 1.0 (张大)
    // 你可能需要根据音量大小动态计算这个值
      // 映射曲线：增强低音量响应
    const x = Math.min(1, Math.max(0, rawVolume));
    const y = 1 - Math.pow(1 - x, 1.5); // 可调指数
    const finalValue = Math.max(0.05, y * 0.8); // 最小张嘴 5%，最大 80%
    live2dModel.internalModel.coreModel.setParameterValueById(PARAM_MOUTH_OPEN_Y, finalValue);
  }
};

// 将方法暴露给父组件
defineExpose({
  setMouthOpen
});
</script>

<style scoped>
.live2d-container, canvas {
  width: 100%;
  height: 100%;
  display: block;
}
</style>