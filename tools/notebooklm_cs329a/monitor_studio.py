#!/usr/bin/env python3
"""Read-only status scan for CS329A NotebookLM Studio generations."""

from __future__ import annotations

import json
import time
from pathlib import Path

from generate_studio import StudioGenerator
from import_notebooks import ALL_TITLE, PACKAGE, load_groups


ROOT = Path(__file__).resolve().parent
STATUS = ROOT / "generation_status.json"


def main() -> int:
    generator = StudioGenerator()
    titles = [str(group["title"]) for group in load_groups().values()] + [ALL_TITLE]
    result: dict[str, object] = {
        "notebooks": {},
    }

    for title in titles:
        generator.close_customizer()
        if not generator.open_existing(title):
            raise RuntimeError(f"Notebook is not visible: {title}")
        generator.studio_tab()
        # Studio cards are populated asynchronously after the tab opens. A
        # short wait can observe an empty list between loading frames.
        time.sleep(3)
        def read_cards() -> list[str]:
            found: list[str] = []
            for node in generator.d.xpath("//*").all():
                info = node.info
                bounds = info.get("bounds", {})
                description = info.get("contentDescription") or info.get("text") or ""
                if (
                    info.get("packageName") == PACKAGE
                    and info.get("className") == "android.view.View"
                    and bounds.get("left") == 42
                    and bounds.get("right") == 1038
                    and bounds.get("top", 0) >= 1600
                    and description
                ):
                    found.append(description)
            return found

        cards = read_cards()
        if not cards:
            # Some app frames retain an empty Studio list while cached output
            # cards reload. Switch tabs once and read again before reporting.
            generator.sources_tab()
            generator.studio_tab()
            time.sleep(3)
            cards = read_cards()
        generating = sum("正在生成" in card for card in cards)
        failed = sum("失败" in card for card in cards)
        completed = len(cards) - generating - failed
        result["notebooks"][title] = {
            "cards": cards,
            "generating": generating,
            "completed": completed,
            "failed": failed,
        }
        generator.log(
            f"Studio status: {title} — completed={completed}, "
            f"generating={generating}, failed={failed}"
        )

    temporary = STATUS.with_suffix(".json.tmp")
    temporary.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    temporary.replace(STATUS)
    totals = {key: 0 for key in ("completed", "generating", "failed")}
    for item in result["notebooks"].values():
        for key in totals:
            totals[key] += item[key]
    generator.log(f"TOTAL: {totals}")
    return 1 if totals["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
