from __future__ import annotations

from pathlib import Path


def build_source_manifest(project_name: str, source_files: list[Path]) -> dict[str, object]:
    return {
        "project_name": project_name,
        "source_files": [
            {
                "filename": path.name,
                "relative_path": path.name,
            }
            for path in source_files
        ],
    }
