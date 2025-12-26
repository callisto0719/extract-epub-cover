from __future__ import annotations

import argparse
import logging
from pathlib import Path
from typing import Optional, Sequence

from .processor import DEFAULT_COVER_MEMBER, extract_covers


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extract cover images from EPUB archives in a directory.",
    )
    parser.add_argument(
        "--source",
        "-s",
        type=Path,
        required=True,
        help="Path to the directory that holds EPUB files.",
    )
    parser.add_argument(
        "--cover-path",
        default=DEFAULT_COVER_MEMBER,
        help="Path inside the EPUB archive to the cover file (default: item/image/cover.jpg).",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing JPEG files in the source directory.",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="count",
        default=0,
        help="Increase log verbosity (use once for DEBUG).",
    )
    return parser.parse_args(argv)


def configure_logging(verbosity: int) -> None:
    level = logging.INFO if verbosity == 0 else logging.DEBUG
    logging.basicConfig(level=level, format="%(levelname)s: %(message)s")


def validate_source_dir(path: Path) -> Path:
    resolved = path.expanduser().resolve()
    if not resolved.exists():
        raise SystemExit(f"Source directory does not exist: {resolved}")
    if not resolved.is_dir():
        raise SystemExit(f"Source path is not a directory: {resolved}")
    if not any(resolved.iterdir()):
        logging.warning("Source directory %s is empty", resolved)
    return resolved


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    configure_logging(args.verbose)
    source_dir = validate_source_dir(args.source)

    result = extract_covers(
        source_dir,
        cover_member=args.cover_path,
        overwrite=args.overwrite,
    )

    if result.errors:
        return 1
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
