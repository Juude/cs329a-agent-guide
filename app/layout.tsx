import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "CS329A 自进化 AI Agent 导学",
  description: "Stanford CS329A Self-Improving AI Agents 中文导学、官方视频、论文 PDF、作业与项目资源索引。",
  icons: { icon: "/favicon.svg", shortcut: "/favicon.svg" },
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="zh-CN"><body>{children}</body></html>;
}
