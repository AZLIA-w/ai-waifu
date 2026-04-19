const concurrently = require('concurrently');
const path = require('path');

const { result } = concurrently([
//   {
//     command: 'python mcp_http_server.py ./weather.py',
//     name: 'MCP',
//     cwd: path.join(__dirname, 'mcp_service'),
//     env: { ...process.env, PYTHONUNBUFFERED: '1' }  // 实时输出日志
//   },
  {
    command: 'python main.py',
    name: 'Backend',
    cwd: path.join(__dirname, 'backend'),
    env: { ...process.env, PYTHONUNBUFFERED: '1' }
  },
  {
    command: 'npm run dev',
    name: 'Frontend',
    cwd: path.join(__dirname, 'frontend'),
  }
], {
  prefix: '[{name}]',
  timestampFormat: 'HH:mm:ss',
  killOthers: ['failure', 'success'],   // 任一服务退出则终止全部
  restartTries: 0,
});

result.then(
  () => console.log('所有服务已停止'),
  (err) => console.error('服务异常退出:', err)
);