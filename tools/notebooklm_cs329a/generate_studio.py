#!/usr/bin/env python3
"""Generate maximum-detail NotebookLM Studio artifacts for every CS329A notebook.

Each accepted generation request is checkpointed immediately. The script is
safe to resume and never resubmits an artifact already recorded as submitted.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

from import_notebooks import (
    ALL_TITLE,
    PACKAGE,
    NotebookLMImporter,
    load_groups,
)


ROOT = Path(__file__).resolve().parent
PROGRESS = ROOT / "generation_progress.json"
FAILURES = ROOT / "generation_failures.json"
ARTIFACTS = ("audio", "video", "slides")


class StudioGenerator(NotebookLMImporter):
    def __init__(self) -> None:
        super().__init__()
        self.generation_progress: dict[str, dict[str, dict[str, str]]] = (
            json.loads(PROGRESS.read_text(encoding="utf-8"))
            if PROGRESS.exists()
            else {}
        )
        self.generation_failures: dict[str, dict[str, str]] = (
            json.loads(FAILURES.read_text(encoding="utf-8"))
            if FAILURES.exists()
            else {}
        )

    def save_generation_progress(self) -> None:
        temporary = PROGRESS.with_suffix(".json.tmp")
        temporary.write_text(
            json.dumps(self.generation_progress, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        temporary.replace(PROGRESS)

    def save_generation_failures(self) -> None:
        FAILURES.write_text(
            json.dumps(self.generation_failures, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def minimize_termux_overlay(self) -> None:
        if not self.d(packageName="com.termux").exists:
            return
        minimize = self.d(description="最小化")
        if not minimize.exists:
            nodes = self.d(packageName="com.termux")
            if nodes.count:
                bounds = nodes[0].info.get("bounds", {})
                center_x = (bounds.get("left", 75) + bounds.get("right", 929)) // 2
                handle_y = max(140, bounds.get("top", 282) - 52)
                self.d.click(center_x, handle_y)
                minimize.wait(timeout=3)
        if minimize.exists:
            minimize.click()
            self.d(packageName="com.termux").wait_gone(timeout=8)

    def ensure_app(self) -> None:
        self.minimize_termux_overlay()
        super().ensure_app()

    def close_customizer(self) -> None:
        close = self.selector(description="关闭")
        if close.exists:
            close.click()
            close.wait_gone(timeout=8)

    def studio_tab(self) -> None:
        tab = self.selector(descriptionStartsWith="Studio\n第")
        self.need(tab, "Studio tab").click()
        self.need(self.selector(description="生成新内容"), "Studio create section")

    def top_create_button(self, description: str):
        matches = self.selector(description=description)
        for index in range(matches.count):
            candidate = matches[index]
            info = candidate.info
            if info.get("clickable") and info.get("bounds", {}).get("top", 9999) < 1300:
                return candidate
        raise RuntimeError(f"Missing Studio create button: {description}")

    def choose(self, description: str) -> None:
        option = self.need(self.selector(description=description), description)
        if not option.info.get("selected"):
            option.click()
            time.sleep(0.5)
        if not option.info.get("selected"):
            raise RuntimeError(f"Studio option was not selected: {description}")

    def submit_audio(self) -> None:
        self.top_create_button("音频概览").click()
        self.need(self.selector(description="自定义音频概览"), "audio customizer")
        self.choose("长")
        self.need(self.selector(description="生成"), "Generate audio").click()

    def submit_video(self) -> None:
        self.top_create_button("视频概览").click()
        self.need(self.selector(description="自定义视频概览"), "video customizer")
        self.choose("详细说明")
        self.need(self.selector(description="生成"), "Generate video").click()

    def submit_slides(self) -> None:
        self.top_create_button("演示文稿").click()
        self.need(self.selector(description="自定义幻灯片"), "slides customizer")
        detailed = self.selector(descriptionStartsWith="详细演示文稿\n")
        self.need(detailed, "Detailed presentation")
        if not detailed.info.get("selected"):
            detailed.click()
            time.sleep(0.5)
        if not detailed.info.get("selected"):
            raise RuntimeError("Detailed presentation was not selected")
        self.choose("默认")
        self.need(self.selector(description="生成"), "Generate slides").click()

    def wait_for_submit(self, title: str, artifact: str) -> None:
        modal_titles = {
            "audio": "自定义音频概览",
            "video": "自定义视频概览",
            "slides": "自定义幻灯片",
        }
        if not self.selector(description=modal_titles[artifact]).wait_gone(timeout=20):
            raise RuntimeError(f"Generate action was not accepted: {title} / {artifact}")
        self.need(self.selector(description=title), f"return to {title}", timeout=10)

    def submit_artifact(self, title: str, artifact: str) -> None:
        if artifact in self.generation_progress.get(title, {}):
            self.log(f"Already submitted: {title} / {artifact}")
            return
        actions = {
            "audio": self.submit_audio,
            "video": self.submit_video,
            "slides": self.submit_slides,
        }
        try:
            actions[artifact]()
            self.wait_for_submit(title, artifact)
            self.generation_progress.setdefault(title, {})[artifact] = {
                "status": "submitted",
                "spec": {
                    "audio": "长 / 简体中文 / 全部来源",
                    "video": "详细说明 / 简体中文 / 全部来源",
                    "slides": "详细演示文稿 / 默认长度 / 简体中文 / 全部来源",
                }[artifact],
            }
            self.generation_failures.get(title, {}).pop(artifact, None)
            if not self.generation_failures.get(title):
                self.generation_failures.pop(title, None)
            self.save_generation_progress()
            self.save_generation_failures()
            self.log(f"Submitted: {title} / {artifact}")
        except Exception as exc:
            self.generation_failures.setdefault(title, {})[artifact] = str(exc)
            self.save_generation_failures()
            self.capture_failure()
            raise

    def process_notebook_studio(self, title: str) -> None:
        self.close_customizer()
        if not self.open_existing(title):
            raise RuntimeError(f"Notebook is not visible: {title}")
        self.studio_tab()
        for artifact in ARTIFACTS:
            self.submit_artifact(title, artifact)


def main() -> int:
    titles = [str(group["title"]) for group in load_groups().values()] + [ALL_TITLE]
    generator = StudioGenerator()
    try:
        for title in titles:
            generator.process_notebook_studio(title)
    except Exception as exc:
        generator.log(f"FAILED: {type(exc).__name__}: {exc}")
        return 1
    submitted = sum(len(items) for items in generator.generation_progress.values())
    failures = sum(len(items) for items in generator.generation_failures.values())
    generator.log(
        f"COMPLETE: submitted={submitted}/{len(titles) * len(ARTIFACTS)}, "
        f"failures={failures}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
