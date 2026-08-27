# CS329A NotebookLM automation

This directory contains the verified source manifest and resumable Android
automation used to build a NotebookLM library for
`Juude/cs329a-agent-guide`.

## Result

- 34 unique papers grouped into 10 topic notebooks.
- One aggregate notebook with all 34 papers and all 9 public course videos.
- Topic notebooks include their corresponding public lecture video where one
  is available.
- Every notebook has three Studio generations generated and verified in Simplified Chinese:
  - Audio Overview: **Long**, all sources.
  - Video Overview: **Detailed explanation**, all sources.
  - Presentation: **Detailed presentation**, default (longest available)
    length, all sources.

## Files

- `manifest.tsv`: paper titles, groups, notebook titles, and direct URLs.
- `videos.tsv`: topic-to-lecture mapping.
- `all_videos.tsv`: all nine public course lectures.
- `import_notebooks.py`: resumable notebook/source importer.
- `progress.json`: verified source-import checkpoint.
- `generate_studio.py`: resumable maximum-detail Studio generator.
- `generation_progress.json`: verified Studio-generation requests.
- `monitor_studio.py`: read-only Studio status scanner.
- `generation_status.json`: latest observed generation state, when present.

The scripts use direct source URLs; paper PDFs are not downloaded. They target
the NotebookLM Android package
`com.google.android.apps.labs.language.tailwind` through `uiautomator2` and a
local ADB connection at `127.0.0.1:5555`.

## Validation

```sh
python -m py_compile import_notebooks.py generate_studio.py monitor_studio.py
python import_notebooks.py
python generate_studio.py
python monitor_studio.py
```

All mutating scripts checkpoint each accepted operation so interrupted runs can
resume without intentionally resubmitting completed work.
