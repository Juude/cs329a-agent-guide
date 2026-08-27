#!/usr/bin/env python3
"""Create themed NotebookLM notebooks from the CS329A paper manifest.

The script drives only the NotebookLM Android package and checkpoints every
successfully imported URL so an interrupted run can resume safely.
"""

from __future__ import annotations

import csv
import json
import re
import time
from collections import OrderedDict
from pathlib import Path

import uiautomator2 as u2


PACKAGE = "com.google.android.apps.labs.language.tailwind"
DEVICE = "127.0.0.1:5555"
ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "manifest.tsv"
THEME_VIDEOS = ROOT / "videos.tsv"
ALL_VIDEOS = ROOT / "all_videos.tsv"
PROGRESS = ROOT / "progress.json"
FAILURES = ROOT / "video_failures.json"
ALL_TITLE = "CS329A · 全部论文（34 篇）"


def load_groups() -> OrderedDict[str, dict[str, object]]:
    groups: OrderedDict[str, dict[str, object]] = OrderedDict()
    with MANIFEST.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            group = groups.setdefault(
                row["group"],
                {"title": row["notebook"], "urls": []},
            )
            group["urls"].append({"kind": "website", "url": row["url"]})
    with THEME_VIDEOS.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            groups[row["group"]]["urls"].append(
                {"kind": "youtube", "url": row["url"]}
            )
    return groups


def load_all_videos() -> list[dict[str, str]]:
    with ALL_VIDEOS.open(encoding="utf-8", newline="") as handle:
        return [
            {"kind": "youtube", "url": row["url"]}
            for row in csv.DictReader(handle, delimiter="\t")
        ]


class NotebookLMImporter:
    def __init__(self) -> None:
        self.d = u2.connect(DEVICE)
        self.progress: dict[str, list[str]] = (
            json.loads(PROGRESS.read_text(encoding="utf-8"))
            if PROGRESS.exists()
            else {}
        )
        self.video_failures: dict[str, list[str]] = (
            json.loads(FAILURES.read_text(encoding="utf-8"))
            if FAILURES.exists()
            else {}
        )

    def log(self, message: str) -> None:
        print(time.strftime("[%H:%M:%S]"), message, flush=True)

    def save_progress(self) -> None:
        temporary = PROGRESS.with_suffix(".json.tmp")
        temporary.write_text(
            json.dumps(self.progress, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        temporary.replace(PROGRESS)

    def save_failures(self) -> None:
        FAILURES.write_text(
            json.dumps(self.video_failures, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def selector(self, **kwargs):
        return self.d(packageName=PACKAGE, **kwargs)

    def ensure_app(self) -> None:
        # ColorOS can report the Termux task as current after its floating
        # window has been reparented, even while only NotebookLM is visible.
        # Trust the live package-scoped node tree, and reject a real Termux
        # overlay if its nodes are still visible.
        if self.d(packageName=PACKAGE).exists and not self.d(packageName="com.termux").exists:
            return
        if self.d.app_current().get("package") != PACKAGE:
            self.d.app_start(PACKAGE, stop=False)
        if not self.d(packageName=PACKAGE).wait(timeout=8):
            raise RuntimeError(f"NotebookLM did not become visible: {self.d.app_current()}")
        if self.d(packageName="com.termux").exists:
            raise RuntimeError("Termux floating window is covering NotebookLM")

    def need(self, selector, label: str, timeout: float = 8):
        self.ensure_app()
        if not selector.wait(timeout=timeout):
            raise RuntimeError(f"Missing NotebookLM control: {label}; current={self.d.app_current()}")
        return selector

    def goto_home(self) -> None:
        self.ensure_app()
        for _ in range(7):
            cancel = self.selector(description="取消")
            if cancel.exists:
                cancel.click()
                time.sleep(0.7)
                continue
            # NotebookLM keeps Home nodes accessible behind the full-screen
            # source chooser. Close the foreground chooser before trusting
            # the behind-sheet New button or notebook cards.
            if (
                self.selector(description="网站").exists
                and self.selector(description="YouTube").exists
            ):
                close = self.selector(description="关闭")
                back = self.selector(description="返回")
                if close.exists:
                    close.click()
                    close.wait_gone(timeout=5)
                elif back.exists:
                    back.click()
                else:
                    self.d.press("back")
                time.sleep(1)
                continue
            if self.selector(description="新建").exists:
                return
            back = self.selector(description="返回")
            if back.exists:
                back.click()
            else:
                self.d.press("back")
            time.sleep(1)
            self.ensure_app()
        raise RuntimeError("Could not return to the NotebookLM notebook list")

    def find_card(self, title: str, timeout: float = 8):
        self.goto_home()
        card = self.selector(descriptionContains=title)
        if card.exists:
            card_bounds = card.info.get("visibleBounds", card.info.get("bounds", {}))
            new = self.selector(description="新建")
            new_bounds = (
                new.info.get("visibleBounds", new.info.get("bounds", {}))
                if new.exists
                else {}
            )
            overlaps_new = bool(card_bounds and new_bounds) and not (
                card_bounds["right"] <= new_bounds["left"]
                or card_bounds["left"] >= new_bounds["right"]
                or card_bounds["bottom"] <= new_bounds["top"]
                or card_bounds["top"] >= new_bounds["bottom"]
            )
            if not overlaps_new:
                return card
            self.log(f"Notebook card is obscured by New button; using search: {title}")

        search = self.selector(description="搜索")
        if not search.exists:
            return None
        search.click()
        edit = self.selector(className="android.widget.EditText")
        if not edit.wait(timeout=4):
            return None
        edit.set_text(title)
        card = self.selector(descriptionContains=title)
        if card.wait(timeout=timeout):
            return card
        cancel = self.selector(description="取消")
        if cancel.exists:
            cancel.click()
        return None

    def open_existing(self, title: str) -> bool:
        for attempt in range(3):
            card = self.find_card(title)
            if card is None:
                return False
            card.click()
            if self.selector(description=title).wait(timeout=10):
                self.log(f"Opened existing notebook: {title}")
                return True
            self.log(
                f"Opened card title did not match (attempt {attempt + 1}/3); "
                "returning Home"
            )
        raise RuntimeError(f"Could not safely open notebook: {title}")

    def sources_tab(self) -> None:
        if self.selector(description="添加来源").exists:
            return
        tab = self.selector(descriptionStartsWith="来源\n第")
        self.need(tab, "Sources tab").click()
        self.need(self.selector(description="添加来源"), "Add source")

    def import_url_dialog(self, url: str, kind: str) -> None:
        source_type = "YouTube" if kind == "youtube" else "网站"
        self.need(self.selector(description=source_type), f"{source_type} source").click()
        edit = self.need(
            self.selector(className="android.widget.EditText"),
            "Website URL input",
        )
        edit.set_text(url)
        add = self.need(self.selector(description="添加"), "Add URL")
        add.click()
        # Occasionally the first accessibility click only dismisses IME
        # focus. If the same URL dialog is still visible, submit once more.
        time.sleep(2)
        if edit.exists and add.exists:
            self.log("URL dialog still visible after first submit; retrying Add")
            add.click()

    def rename_current(self, title: str) -> None:
        self.need(self.selector(description="更多选项"), "More options").click()
        self.need(
            self.selector(description="重命名笔记本"),
            "Rename notebook menu item",
        ).click()
        edit = self.need(
            self.selector(className="android.widget.EditText"),
            "Notebook name input",
        )
        edit.set_text(title)
        self.need(self.selector(description="重命名"), "Rename confirmation").click()
        self.need(self.selector(description=title), f"renamed title {title}")

    def create_notebook(self, title: str, first_source: dict[str, str]) -> None:
        first_url = first_source["url"]
        source_type = "YouTube" if first_source["kind"] == "youtube" else "网站"
        # The home feed can refresh immediately after search is closed.  On a
        # stale accessibility tree, the first tap may open a notebook card
        # that moved under the old New-button node.  Verify the source chooser
        # before entering a URL and retry from Home without modifying data.
        for attempt in range(3):
            self.goto_home()
            self.need(self.selector(description="新建"), "New notebook").click()
            if self.selector(description=source_type).wait(timeout=5):
                break
            self.log(
                f"New-notebook chooser not visible (attempt {attempt + 1}/3); "
                "returning Home"
            )
        else:
            raise RuntimeError("Could not open the new-notebook source chooser")
        self.import_url_dialog(first_url, first_source["kind"])
        self.need(self.selector(description="更多选项"), "created notebook", timeout=45)
        self.need(self.selector(description=first_url), f"processed source {first_url}", timeout=90)
        self.rename_current(title)
        done = self.progress.setdefault(title, [])
        if first_url not in done:
            done.append(first_url)
            self.save_progress()
        self.log(f"Created notebook: {title} (1 source)")

    def add_source(self, title: str, source: dict[str, str]) -> bool:
        url = source["url"]
        kind = source["kind"]
        self.ensure_app()
        if not self.selector(description=title).exists:
            if not self.open_existing(title):
                raise RuntimeError(f"Notebook disappeared: {title}")
        self.sources_tab()
        if self.selector(description=url).exists:
            done = self.progress.setdefault(title, [])
            if url not in done:
                done.append(url)
                self.save_progress()
            self.log(f"Already present: {url}")
            return True
        self.need(self.selector(description="添加来源"), "Add source").click()
        self.import_url_dialog(url, kind)
        self.need(self.selector(description=title), f"return to {title}", timeout=45)
        expected = len(self.progress.setdefault(title, [])) + 1
        if kind == "website":
            self.need(self.selector(description=url), f"processed source {url}", timeout=90)
        else:
            # YouTube transcripts are accepted immediately but can take many
            # minutes to affect the source count. Record the one-time submit
            # as pending and reconcile all videos from notebook counts later.
            pending = self.video_failures.setdefault(title, [])
            if url not in pending:
                pending.append(url)
                self.save_failures()
            self.log(f"Submitted YouTube source; awaiting count: {url}")
            return False
        done = self.progress.setdefault(title, [])
        if url not in done:
            done.append(url)
            self.save_progress()
        self.log(f"Added {len(done)}: {url}")
        return True

    def verify_count(
        self,
        title: str,
        expected: int,
        *,
        timeout: float = 90,
        strict: bool = True,
    ) -> bool:
        deadline = time.time() + timeout
        while time.time() < deadline:
            card = self.find_card(title, timeout=5)
            if card is not None:
                description = card.info.get("contentDescription", "")
                match = re.search(r"(\d+) 个来源", description)
                if match and int(match.group(1)) == expected:
                    self.log(f"Verified: {title} — {expected} sources")
                    return True
            time.sleep(3)
        if strict:
            raise RuntimeError(f"Source-count verification failed: {title} != {expected}")
        return False

    def notebook_count(self, title: str) -> int | None:
        card = self.find_card(title, timeout=5)
        if card is None:
            return None
        description = card.info.get("contentDescription", "")
        match = re.search(r"(\d+) 个来源", description)
        return int(match.group(1)) if match else None

    def reconcile_delayed_theme_video(self, title: str) -> None:
        pending = list(self.video_failures.get(title, []))
        if not pending:
            return
        completed = self.progress.setdefault(title, [])
        actual = self.notebook_count(title)
        # All pending URLs were submitted exactly once. Once the total count
        # has grown by the full pending set, every URL is accounted for. This
        # works for one-video theme notebooks and the nine-video aggregate.
        if actual != len(set(completed)) + len(pending):
            return
        completed.extend(url for url in pending if url not in completed)
        self.video_failures.pop(title, None)
        self.save_progress()
        self.save_failures()
        self.log(f"Reconciled {len(pending)} delayed YouTube source(s): {title}")

    def process_notebook(self, title: str, sources: list[dict[str, str]]) -> None:
        exists = self.open_existing(title)
        if not exists:
            if self.progress.get(title):
                raise RuntimeError(
                    f"Checkpointed notebook is not visible; refusing duplicate: {title}"
                )
            self.create_notebook(title, sources[0])
        else:
            self.reconcile_delayed_theme_video(title)
        completed = set(self.progress.get(title, []))
        for source in sources:
            url = source["url"]
            if url in completed:
                continue
            if source["kind"] == "youtube" and url in self.video_failures.get(title, []):
                self.log(f"Known rejected YouTube source, skipping retry: {url}")
                continue
            if self.add_source(title, source):
                completed.add(url)
        self.reconcile_delayed_theme_video(title)
        if self.video_failures.get(title):
            actual = self.notebook_count(title)
            self.log(
                f"Pending YouTube count: {title} — current={actual}, "
                f"pending={len(self.video_failures[title])}"
            )
            return
        self.verify_count(title, len(set(self.progress.get(title, []))))

    def capture_failure(self) -> None:
        try:
            self.d.screenshot(str(ROOT / "failure.png"))
            (ROOT / "failure.xml").write_text(
                self.d.dump_hierarchy(compressed=True),
                encoding="utf-8",
            )
        except Exception:
            pass


def main() -> int:
    groups = load_groups()
    importer = NotebookLMImporter()
    try:
        all_papers: list[dict[str, str]] = []
        # Finish the durable paper library first. YouTube transcription can
        # take many minutes and should not block creation of later notebooks.
        for group in groups.values():
            title = str(group["title"])
            paper_sources = [
                source for source in group["urls"] if source["kind"] == "website"
            ]
            importer.process_notebook(title, paper_sources)
            all_papers.extend(paper_sources)
        paper_urls = [source["url"] for source in all_papers]
        if len(paper_urls) != 34 or len(set(paper_urls)) != 34:
            raise RuntimeError(f"Manifest integrity error: {len(paper_urls)} paper URLs")
        importer.process_notebook(ALL_TITLE, all_papers)

        # Add videos only after every paper notebook has been verified.
        for group in groups.values():
            importer.process_notebook(str(group["title"]), list(group["urls"]))
        importer.process_notebook(ALL_TITLE, all_papers + load_all_videos())
    except Exception as exc:
        importer.capture_failure()
        importer.log(f"FAILED: {type(exc).__name__}: {exc}")
        return 1
    pending = sum(len(urls) for urls in importer.video_failures.values())
    importer.log(
        "COMPLETE: 10 themed notebooks + 1 all-papers notebook; "
        f"pending YouTube imports={pending}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
