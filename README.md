# CS329A 自进化 AI Agent 导学

Stanford CS329A **Self-Improving AI Agents**（Autumn 2025）的中文导学网站，面向希望系统学习 Agent 验证、搜索、规划、工具反馈、强化学习、记忆与长程评测的开发者。

## 在线访问

- 导学网站：https://cs329a-agent-guide.jinde-song.chatgpt.site
- Stanford 官方课程页：https://cs329a.stanford.edu/
- 官方公开视频播放列表：https://www.youtube.com/playlist?list=PLangBM27OtEA

## 网站内容

- 9 段 Stanford Online 官方公开视频
- 34 篇课程指定论文，按 10 个主题整理
- 4 阶段中文学习路线
- 3 个 Fall 2025 官方作业仓库
- 5 组往期项目论文与海报
- Android Chrome 外链入口

课程表包含约 20 次课堂安排，但目前并非所有课堂录像和 slides 都公开。本项目只收录可核验的官方资源与论文链接，不重新分发课程视频或论文文件。

## 本地运行

环境要求：Node.js 22.13 或更高版本。

```bash
npm ci
npm run dev
```

生产构建：

```bash
npm run build
```

## 主要文件

- `app/page.tsx`：课程内容、学习路线和资源索引
- `app/globals.css`：网站视觉与响应式样式
- `app/layout.tsx`：页面元数据
- `.openai/hosting.json`：ChatGPT Sites 项目标识与资源绑定
- `package.json`：依赖和运行命令

## 技术栈

- React 19
- Next.js / Vinext
- TypeScript
- Tailwind CSS
- Cloudflare Workers / ChatGPT Sites

## 版权与许可

网站代码以 [MIT License](LICENSE) 发布。

Stanford、CS329A、课程录像、论文、作业以及其他第三方资料的版权归其各自权利人所有。MIT License 不适用于这些外部内容；本项目仅提供导学、评论和链接索引。
