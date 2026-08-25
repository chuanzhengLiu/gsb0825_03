<template>
  <div class="card">
    <h1 class="page-title">☕ 手冲咖啡萃取计时器</h1>
    <p>为每一次冲煮记录参数、对比风味、找到属于你的最佳方案。</p>
    <div class="grid-2" style="margin-top: 20px">
      <router-link to="/timer" class="btn btn-accent">开始计时</router-link>
      <router-link to="/recipes" class="btn">浏览方案</router-link>
    </div>
  </div>

  <div class="card">
    <h2>核心功能</h2>
    <ul>
      <li>🕐 分段计时 + 浏览器提示音 + 桌面通知</li>
      <li>📖 V60 / 法压 / 爱乐压 / 虹吸等冲煮方案库</li>
      <li>📝 记录豆种、研磨、水温、时间与风味自评</li>
      <li>📊 同支豆子多参数对比，推荐最优方案</li>
      <li>🧪 根据粉重与液重估算萃取率</li>
      <li>🌐 生成冲煮卡片分享至社区</li>
    </ul>
  </div>
</template>
