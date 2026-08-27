"use client";

import { useState } from "react";

const videos = [
  { n: "01", title: "Course Overview", zh: "课程全景：从扩展定律到自进化闭环", url: "https://www.youtube.com/watch?v=6YnLB0XbTnI", phase: "地图" },
  { n: "02", title: "Test-Time Compute Scaling", zh: "测试时计算：采样、搜索与 verifier", url: "https://www.youtube.com/watch?v=-Ggc37xLj_Y", phase: "推理" },
  { n: "03", title: "Robust Verification", zh: "可靠验证：结果奖励与过程奖励", url: "https://www.youtube.com/watch?v=p7TdPUcPoik", phase: "验证" },
  { n: "04", title: "Learning from Feedback with Tools / Code", zh: "从工具与代码执行反馈中学习", url: "https://www.youtube.com/watch?v=Lxh9RF5S-K0", phase: "反馈" },
  { n: "05", title: "Multi-Step Reasoning / Planning", zh: "多步推理与规划：树搜索和任务分解", url: "https://www.youtube.com/watch?v=Ml_fp9XkB8Y", phase: "规划" },
  { n: "06", title: "Train-Time Scaling / Scaling RL", zh: "训练时扩展：自训练、GRPO 与大规模 RL", url: "https://www.youtube.com/watch?v=yVnmHSAy3ck", phase: "训练" },
  { n: "07", title: "Search & Deep Research Agents", zh: "搜索与深度研究 Agent 的自我改进", url: "https://www.youtube.com/watch?v=Uni9dqyuuDM", phase: "搜索" },
  { n: "08", title: "Agentic Evaluations & Long-Horizon Tasks", zh: "Agent 评测与长程任务", url: "https://www.youtube.com/watch?v=8JAqLnTaZu4", phase: "评测" },
  { n: "09", title: "Future Research Areas", zh: "开放问题与未来研究方向", url: "https://www.youtube.com/watch?v=AyO6wyu4DEg", phase: "研究" },
];

const phases = [
  { id: "A", title: "先建立闭环", lessons: "1–3", time: "约 4 小时", goal: "理解自进化不是“模型自己变聪明”，而是生成、验证、选择、反馈四步闭环。", output: "画出一个最小 self-improvement loop，并说清 verifier 为什么是瓶颈。" },
  { id: "B", title: "让 Agent 会行动", lessons: "4–5", time: "约 3 小时", goal: "把工具、代码执行、搜索和规划看作可以产生外部反馈的环境。", output: "实现一个带工具反馈、失败重试和停止条件的迷你 Agent。" },
  { id: "C", title: "把反馈变成学习", lessons: "6–7", time: "约 3 小时", goal: "区分 test-time scaling、synthetic data 与 train-time RL 三种改进位置。", output: "为同一任务比较 best-of-N、搜索和训练三种预算分配。" },
  { id: "D", title: "证明它真的更好", lessons: "8–9", time: "约 3 小时", goal: "学会设计长程评测，避免只看单步成功率或让生成者给自己打分。", output: "写一份含成功标准、预算、失败分类与人工复核的 eval spec。" },
];

const paperGroups = [
  {
    title: "测试时计算扩展", code: "TTC", lesson: "Lecture 2",
    takeaway: "多采样只有在能可靠选出正确答案时，才会转化成能力提升。",
    papers: [
      ["Large Language Monkeys", "2407.21787", true],
      ["Archon: Architecture Search for Inference-Time Techniques", "2409.15254", false],
      ["Scaling LLM Test-Time Compute Optimally", "2408.03314", true],
      ["How Do Large Language Monkeys Get Their Power (Laws)?", "2502.17578", false],
    ],
  },
  {
    title: "可靠验证", code: "VERIFY", lesson: "Lecture 3",
    takeaway: "生成器变强并不代表 verifier 同步变强；弱验证会让搜索放大错误。",
    papers: [
      ["Shrinking the Generation–Verification Gap", "2506.18203", true],
      ["Training Verifiers to Solve Math Word Problems", "2110.14168", false],
      ["Let's Verify Step by Step", "2305.20050", true],
      ["Math-Shepherd", "2312.08935", false],
    ],
  },
  {
    title: "工具与执行反馈", code: "ACT", lesson: "Lecture 4",
    takeaway: "工具把语言模型放进可观察、可验证的环境，执行结果成为学习信号。",
    papers: [
      ["ReAct: Reasoning and Acting", "2210.03629", true],
      ["RLEF: Grounding Code LLMs in Execution Feedback", "2410.02089", true],
      ["Constitutional AI", "2212.08073", false],
    ],
  },
  {
    title: "多步推理与规划", code: "PLAN", lesson: "Lecture 5",
    takeaway: "真正的长程任务需要分解、搜索、回退和动态分配计算，而不是更长的单次 CoT。",
    papers: [
      ["SWiRL: Synthetic Data & Multi-Step RL", "2504.04736", true],
      ["Language Agent Tree Search", "2310.04406", true],
      ["SPRINT: Interleaved Planning & Parallelized Execution", "2506.05745", false],
      ["ADaPT: As-Needed Decomposition and Planning", "2311.05772", false],
      ["Wider or Deeper? Adaptive Branching Tree Search", "2503.04412", false],
    ],
  },
  {
    title: "训练时扩展与 RL", code: "TRAIN", lesson: "Lecture 6",
    takeaway: "测试时筛选出的高质量轨迹，可以反过来成为下一轮训练数据。",
    papers: [
      ["STaR: Bootstrapping Reasoning With Reasoning", "2203.14465", true],
      ["DeepSeekMath & GRPO", "2402.03300", true],
      ["DAPO: Open-Source LLM RL at Scale", "2503.14476", false],
    ],
  },
  {
    title: "开放式自我改进", code: "EVOLVE", lesson: "Lecture 7 前置",
    takeaway: "系统不只改答案，也可以搜索 Agent 架构、代码甚至研究过程本身。",
    papers: [
      ["Darwin Gödel Machine", "2505.22954", true],
      ["The AI Scientist", "2408.06292", false],
      ["AlphaEvolve Technical Report", "https://storage.googleapis.com/deepmind-media/DeepMind.com/Blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/AlphaEvolve.pdf", true],
    ],
  },
  {
    title: "搜索与研究 Agent", code: "SEARCH", lesson: "Lecture 7",
    takeaway: "把生成与搜索结合，通过大量候选、筛选和迭代逼近稀有的高质量解。",
    papers: [
      ["Competition-Level Code Generation with AlphaCode", "2203.07814", true],
      ["AlphaCode 2 Technical Report", "https://storage.googleapis.com/deepmind-media/AlphaCode2/AlphaCode2_Tech_Report.pdf", false],
      ["Search-o1", "2501.05366", false],
    ],
  },
  {
    title: "软件工程 Agent", code: "CODE", lesson: "Course schedule 13",
    takeaway: "代码天然可执行、可测试，是研究 test-time scaling 与 Agent 接口的理想实验场。",
    papers: [
      ["CodeMonkeys", "2501.14723", true],
      ["KernelBench", "2502.10517", true],
      ["LLM Optimizers via Agent–System Interfaces", "2410.15625", false],
    ],
  },
  {
    title: "Agent 记忆", code: "MEMORY", lesson: "Course schedule 14",
    takeaway: "记忆不是把所有历史塞回上下文，而是选择、压缩、组织和复用状态。",
    papers: [
      ["Cartridges: Long Context via Self-Study", "2506.06266", false],
      ["MemGPT: Towards LLMs as Operating Systems", "2310.08560", true],
      ["CacheBlend: Cached Knowledge Fusion for RAG", "2405.16444", false],
    ],
  },
  {
    title: "Agent 评测", code: "EVAL", lesson: "Lecture 8",
    takeaway: "长程能力要同时衡量成功、耗时、成本、可恢复性和失败模式。",
    papers: [
      ["Measuring AI Ability to Complete Long Tasks", "2503.14499", true],
      ["GDPval: Economically Valuable Tasks", "2510.04374", true],
      ["DeepScholar-Bench", "2508.20033", false],
    ],
  },
] as const;

const homeworks = [
  { n: "01", title: "Test-time compute scaling", note: "重复采样、候选选择与推理时扩展", url: "https://github.com/stanford-cs329a/cs329a-homework1-fall2025-public" },
  { n: "02", title: "Reasoning & code execution", note: "含 notebook、HumanEval 沙箱与 Docker 安全执行", url: "https://github.com/stanford-cs329a/cs329a-homework2-fall2025-public" },
  { n: "03", title: "Agent techniques", note: "Fall 2025 官方 Jupyter Notebook 作业仓库", url: "https://github.com/stanford-cs329a/cs329a-homework3-fall2025-public" },
];

const projects = [
  { title: "AppBench", desc: "评测 AI 生成 Web 应用的功能、可用性与用户对齐", paper: "appbench.pdf", poster: "appbenchposter.pdf" },
  { title: "PRIME", desc: "反思式、多 Agent 的 MCTS 规划与任务分解", paper: "prime.pdf", poster: "primeposter.pdf" },
  { title: "Math Reasoning + GRPO", desc: "蒸馏、GRPO 与多 Agent PRM 重排", paper: "enhancing.pdf", poster: "enhancingposter.pdf" },
  { title: "Effective Meta-Agents", desc: "自动设计 Agent 的互补性、成本与效率边界", paper: "batu.pdf", poster: "batuposter.pdf" },
  { title: "ARCHON Augmented", desc: "规划、Web 组件与推理时架构搜索", paper: "archon.pdf", poster: "archonposter.pdf" },
];

function paperUrl(value: string) {
  return value.startsWith("http") ? value : `https://arxiv.org/pdf/${value}`;
}

const siteUrl = "https://cs329a-agent-guide.jinde-song.chatgpt.site";

function chromeIntent(url: string) {
  const parsed = new URL(url);
  const destination = `${parsed.host}${parsed.pathname}${parsed.search}`;
  return `intent://${destination}#Intent;scheme=${parsed.protocol.replace(":", "")};package=com.android.chrome;S.browser_fallback_url=${encodeURIComponent(url)};end`;
}

function ExternalActions({ url, compact = false }: { url: string; compact?: boolean }) {
  return (
    <span className={compact ? "link-actions compact" : "link-actions"}>
      <a className="chrome-link" href={chromeIntent(url)} aria-label="使用 Chrome 打开">Chrome</a>
      <a className="plain-link" href={url}>当前页打开</a>
    </span>
  );
}

export default function Home() {
  const [query, setQuery] = useState("");
  const visibleVideos = videos.filter((video) =>
    `${video.title} ${video.zh} ${video.phase}`.toLowerCase().includes(query.toLowerCase()),
  );

  return (
    <main>
      <header className="topbar">
        <a className="brand" href="#top" aria-label="返回顶部">
          <span className="brand-mark">CS329A</span><span>自进化 Agent 导学</span>
        </a>
        <nav aria-label="主导航">
          <a href="#route">路线</a><a href="#lectures">录像</a><a href="#resources">论文</a><a href="#practice">作业</a><a href="#projects">项目</a>
        </nav>
        <a className="header-chrome" href={chromeIntent(siteUrl)}>用 Chrome 打开本站</a>
      </header>

      <section className="hero" id="top">
        <div className="hero-copy">
          <p className="eyebrow">Stanford · Autumn 2025 <span>资源已核验</span></p>
          <h1>让 Agent<br /><em>学会改进自己</em></h1>
          <p className="hero-lead">一份面向 Agent 工程师的 CS329A 中文导学。先理解验证闭环，再进入搜索、规划、RL、记忆与长程评测。</p>
          <div className="hero-actions">
            <a className="primary-button" href="#route">从学习路线开始</a>
            <a className="secondary-button" href={chromeIntent("https://www.youtube.com/playlist?list=PLangBM27OtEA")}>Chrome 播放课程</a>
          </div>
          <p className="browser-note">在 ChatGPT 内点击外部资源时，优先使用蓝色的 Chrome 按钮。</p>
        </div>
        <aside className="trace-panel" aria-label="自我改进运行轨迹">
          <div className="trace-head"><span>SELF_IMPROVEMENT.RUN</span><span className="trace-status">ACTIVE</span></div>
          <div className="trace-body">
            <div className="trace-step"><span>01</span><div><b>Generate</b><small>产生多个候选解</small></div><i>done</i></div>
            <div className="trace-step"><span>02</span><div><b>Verify</b><small>执行测试或过程评分</small></div><i>critical</i></div>
            <div className="trace-step"><span>03</span><div><b>Select</b><small>保留可靠轨迹</small></div><i>done</i></div>
            <div className="trace-step"><span>04</span><div><b>Learn</b><small>反馈进入下一次推理或训练</small></div><i>loop</i></div>
          </div>
          <dl className="stats">
            <div><dt>9</dt><dd>官方公开视频</dd></div><div><dt>34</dt><dd>课程指定论文</dd></div><div><dt>3</dt><dd>公开作业仓库</dd></div>
          </dl>
        </aside>
      </section>

      <section className="notice" id="truth">
        <span className="notice-label">公开资源边界</span>
        <p><strong>9 段公开视频不是全部课堂。</strong> 课程表有 20 次安排；嘉宾课和中期展示等未见公开录像。官方也未提供 slides 下载，因此这里收录指定论文 PDF，不采用来源不明的课件。</p>
        <ExternalActions url="https://cs329a.stanford.edu/" compact />
      </section>

      <section className="section" id="route">
        <div className="section-heading">
          <div><p className="section-label">Learning loop</p><h2>四阶段，不按课表机械刷完</h2></div>
          <p>建议每阶段先看录像，再读 1 篇核心论文，最后完成一个小产出。其余论文按问题查阅。</p>
        </div>
        <div className="phase-grid">
          {phases.map((phase) => (
            <article className="phase-card" key={phase.id}>
              <div className="phase-top"><span className="phase-id">{phase.id}</span><span>{phase.time}</span></div>
              <h3>{phase.title}</h3><p className="phase-lessons">对应录像 {phase.lessons}</p><p>{phase.goal}</p>
              <div className="phase-output"><span>阶段产出</span>{phase.output}</div>
            </article>
          ))}
        </div>
      </section>

      <section className="section dark-section" id="lectures">
        <div className="section-heading light">
          <div><p className="section-label">Public recordings</p><h2>9 段公开核心课</h2></div>
          <div className="search-box"><span>⌕</span><input aria-label="搜索课程" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="搜索主题：verifier、规划、评测…" /></div>
        </div>
        <div className="lecture-list">
          {visibleVideos.map((video) => (
            <article className="lecture-row" key={video.n}>
              <span className="lecture-number">{video.n}</span>
              <span className="lecture-title"><strong>{video.title}</strong><small>{video.zh}</small></span>
              <span className="lecture-tag">{video.phase}</span>
              <ExternalActions url={video.url} compact />
            </article>
          ))}
          {visibleVideos.length === 0 && <p className="empty">没有匹配课程，换个关键词试试。</p>}
        </div>
      </section>

      <section className="section resources-section" id="resources">
        <div className="section-heading">
          <div><p className="section-label">Paper library</p><h2>34 篇指定论文，按问题阅读</h2></div>
          <p><span className="must-key">★ 先读</span> 是每组最适合建立骨架的论文。全部链接均来自课程官方 reading list，并直接打开论文 PDF。</p>
        </div>
        <div className="paper-groups">
          {paperGroups.map((group, index) => (
            <details className="paper-group" key={group.code} open={index < 2}>
              <summary>
                <span className="paper-code">{group.code}</span>
                <span className="paper-name"><strong>{group.title}</strong><small>{group.lesson}</small></span>
                <span className="paper-count">{group.papers.length} PDFs</span>
                <span className="plus">＋</span>
              </summary>
              <div className="paper-body">
                <p className="group-takeaway">{group.takeaway}</p>
                <div className="paper-links">
                  {group.papers.map(([title, url, must]) => (
                    <article key={title}>
                      <span>{must ? "★ 先读" : "选读"}</span><strong>{title}</strong>
                      <ExternalActions url={paperUrl(url)} compact />
                    </article>
                  ))}
                </div>
              </div>
            </details>
          ))}
        </div>
      </section>

      <section className="section practice-section" id="practice">
        <div className="section-heading">
          <div><p className="section-label">Practice repositories</p><h2>官方作业：把概念跑起来</h2></div>
          <p>公开仓库来自 Stanford CS329A GitHub 组织。运行模型生成代码时，请按仓库说明使用 Docker 沙箱，不要直接在主机执行未知代码。</p>
        </div>
        <div className="homework-grid">
          {homeworks.map((work) => (
            <article className="homework-card" key={work.n}>
              <span className="homework-n">HW · {work.n}</span><h3>{work.title}</h3><p>{work.note}</p>
              <ExternalActions url={work.url} />
            </article>
          ))}
        </div>
      </section>

      <section className="section project-section" id="projects">
        <div className="section-heading">
          <div><p className="section-label">Research examples</p><h2>往期项目：看什么叫研究产出</h2></div>
          <p>来自 Winter 2025 官方 Past Projects。每项同时提供完整论文和一页海报，适合先看海报判断是否值得深读。</p>
        </div>
        <div className="project-list">
          {projects.map((project, index) => (
            <article key={project.title}>
              <span className="project-n">0{index + 1}</span>
              <div><h3>{project.title}</h3><p>{project.desc}</p></div>
              <div className="project-actions">
                <div className="project-resource"><b>海报</b><ExternalActions url={`https://cs329a.stanford.edu/winter2025projects/${project.poster}`} compact /></div>
                <div className="project-resource"><b>论文</b><ExternalActions url={`https://cs329a.stanford.edu/winter2025projects/${project.paper}`} compact /></div>
              </div>
            </article>
          ))}
        </div>
      </section>

      <section className="section final-guide">
        <div className="final-grid">
          <div>
            <p className="section-label">One-sentence test</p>
            <h2>学完后，你应能回答这 5 个问题</h2>
          </div>
          <ol>
            <li><span>01</span>增加 test-time compute，什么时候有效，什么时候只是烧钱？</li>
            <li><span>02</span>为什么 generator–verifier gap 会限制自我改进？</li>
            <li><span>03</span>搜索、规划与 RL 分别在闭环的哪一层起作用？</li>
            <li><span>04</span>Agent 的 memory 应该保存什么、丢弃什么、如何验证？</li>
            <li><span>05</span>一个长程 Agent eval 如何避免被模型“刷榜”？</li>
          </ol>
        </div>
        <div className="source-note">
          <strong>来源与更新说明</strong>
          <div className="source-links">
            <div><span>课程与论文</span><ExternalActions url="https://cs329a.stanford.edu/" compact /></div>
            <div><span>官方播放列表</span><ExternalActions url="https://www.youtube.com/playlist?list=PLangBM27OtEA" compact /></div>
            <div><span>官方 GitHub</span><ExternalActions url="https://github.com/stanford-cs329a" compact /></div>
          </div>
        </div>
      </section>

      <footer><span>CS329A 自进化 AI Agent 导学</span><span>资源核验：2026-08-26 · 非 Stanford 官方网站</span></footer>
    </main>
  );
}
