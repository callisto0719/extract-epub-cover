from __future__ import annotations

import logging
import shutil
import zipfile
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import List

LOGGER = logging.getLogger(__name__)

DEFAULT_COVER_MEMBER = "item/image/cover.jpg"


@dataclass
class CoverExtractionResult:
    """Aggregated result of a cover extraction run."""

    total_epubs: int
    extracted: int
    skipped_missing_cover: int
    skipped_existing_output: int
    errors: int

    @property
    def skipped(self) -> int:
        return self.skipped_missing_cover + self.skipped_existing_output


def discover_epub_files(source_dir: Path) -> List[Path]:
    """Return a sorted list of EPUB files directly under *source_dir*."""

    return sorted(
        path
        for path in source_dir.iterdir()
        if path.is_file() and path.suffix.lower() == ".epub"
    )


def extract_covers(
    source_dir: Path,
    *,
    cover_member: str = DEFAULT_COVER_MEMBER,
    overwrite: bool = False,
) -> CoverExtractionResult:
    """Extract *cover_member* from each EPUB under *source_dir*."""

    source_dir = source_dir.expanduser().resolve()
    epub_files = discover_epub_files(source_dir)
    result = CoverExtractionResult(
        total_epubs=len(epub_files),
        extracted=0,
        skipped_missing_cover=0,
        skipped_existing_output=0,
        errors=0,
    )

    if not epub_files:
        LOGGER.warning("No EPUB files found in %s", source_dir)
        return result

    for epub_path in epub_files:
        try:
            _process_epub(
                epub_path,
                source_dir,
                cover_member=cover_member,
                overwrite=overwrite,
                result=result,
            )
        except zipfile.BadZipFile:
            LOGGER.error("Skipping %s: invalid EPUB archive", epub_path.name)
            result.errors += 1
        except Exception as exc:  # pragma: no cover - safeguard
            LOGGER.error("Failed processing %s: %s", epub_path.name, exc)
            result.errors += 1

    LOGGER.info(
        "Extraction summary - processed: %d, skipped: %d, errors: %d",
        result.extracted,
        result.skipped,
        result.errors,
    )
    return result


def _process_epub(
    epub_path: Path,
    output_dir: Path,
    *,
    cover_member: str,
    overwrite: bool,
    result: CoverExtractionResult,
) -> None:
    """Handle a single EPUB archive."""

    with TemporaryDirectory() as tmp_dir:
        tmp_dir_path = Path(tmp_dir)
        with zipfile.ZipFile(epub_path) as archive:
            try:
                extracted_path_str = archive.extract(cover_member, path=tmp_dir_path)
            except KeyError:
                LOGGER.warning(
                    "Cover %s not found in %s", cover_member, epub_path.name
                )
                result.skipped_missing_cover += 1
                return

        extracted_path = Path(extracted_path_str)
        if not extracted_path.exists():
            extracted_path = tmp_dir_path / Path(cover_member)

        target_name = epub_path.with_suffix(".jpg").name
        target_path = output_dir / target_name

        if target_path.exists() and not overwrite:
            LOGGER.warning(
                "Skipping %s: destination %s already exists",
                epub_path.name,
                target_path.name,
            )
            result.skipped_existing_output += 1
            return

        target_path.parent.mkdir(parents=True, exist_ok=True)

        if overwrite and target_path.exists():
            target_path.unlink()

        shutil.move(str(extracted_path), target_path)
        LOGGER.info("Extracted cover from %s -> %s", epub_path.name, target_path.name)
        result.extracted += 1


__all__ = [
    "CoverExtractionResult",
    "DEFAULT_COVER_MEMBER",
    "discover_epub_files",
    "extract_covers",
]
