import json
import sys
from pathlib import Path
import pymupdf as fitz


def inspect_pdf(path: Path) -> dict:
    chars: list[int] = []
    empty = 0
    lines: list[str] = []

    with fitz.open(path) as doc:
        pages = doc.page_count

        for i, page in enumerate(doc):
            text = page.get_text()
            chars.append(len(text))

            # A page with no text or only whitespace is probably a scanned image
            if not text.strip():
                empty += 1

            if i == 0:
                # 5 non-blank lines of page 1, spaces trimmed
                lines = [ln.strip() for ln in text.splitlines() if ln.strip()][:5]

    return {
        "pages": pages,
        "chars_per_page": chars,
        "empty_pages": empty,
        "first_lines": lines,
    }


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python scripts/inspect_pdf.py <path-to-pdf>")
        sys.exit(1)

    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"File not found: {path}")
        sys.exit(1)

    result = inspect_pdf(path)

    # Vietnamese can't print on wins console, use this setting
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
