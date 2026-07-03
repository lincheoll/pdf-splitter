#!/usr/bin/env python3
"""Split a PDF into multiple files, each under a maximum size (in MB).

Pages are accumulated into a part until adding the next page would exceed the
target size limit, then a new part is started. A single page that is larger than
the limit on its own becomes its own part (it cannot be split further).
"""

import argparse
import io
import os
import sys

try:
    from pypdf import PdfReader, PdfWriter
except ImportError:
    sys.exit(
        "pypdf is not installed.\n"
        "Install dependencies with:  uv sync"
    )


MB = 1024 * 1024


def writer_size(writer: "PdfWriter") -> int:
    """Return the serialized byte size of the current writer state."""
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.tell()


def split_pdf(input_path: str, max_mb: float, output_dir: str | None) -> list[str]:
    max_bytes = int(max_mb * MB)
    if max_bytes <= 0:
        sys.exit("Max size must be greater than 0 MB.")

    reader = PdfReader(input_path)
    total_pages = len(reader.pages)
    if total_pages == 0:
        sys.exit("The PDF has no pages.")

    base = os.path.splitext(os.path.basename(input_path))[0]
    out_dir = output_dir or os.path.dirname(os.path.abspath(input_path))
    os.makedirs(out_dir, exist_ok=True)

    created: list[str] = []
    part_index = 1
    writer = PdfWriter()
    pages_in_part = 0

    def flush(current_writer: "PdfWriter", count: int):
        nonlocal part_index
        if count == 0:
            return
        out_path = os.path.join(out_dir, f"{base}_part{part_index:02d}.pdf")
        with open(out_path, "wb") as f:
            current_writer.write(f)
        size_mb = os.path.getsize(out_path) / MB
        print(f"  -> {os.path.basename(out_path)}  ({size_mb:.2f} MB, {count} pages)")
        created.append(out_path)
        part_index += 1

    for i, page in enumerate(reader.pages):
        writer.add_page(page)
        pages_in_part += 1
        size = writer_size(writer)

        if size > max_bytes and pages_in_part > 1:
            # Roll back the page that pushed us over the limit.
            trimmed = PdfWriter()
            for p in reader.pages[i - (pages_in_part - 1):i]:
                trimmed.add_page(p)
            flush(trimmed, pages_in_part - 1)

            # Start a fresh part containing the rolled-back page.
            writer = PdfWriter()
            writer.add_page(page)
            pages_in_part = 1

    flush(writer, pages_in_part)
    return created


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Split a PDF into parts, each under a maximum size in MB."
    )
    parser.add_argument("input", help="Path to the input PDF file")
    parser.add_argument(
        "max_mb",
        type=float,
        help="Maximum size of each part in MB (e.g. 10)",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        help="Output directory (default: same folder as the input PDF)",
    )
    args = parser.parse_args()

    if not os.path.isfile(args.input):
        sys.exit(f"File not found: {args.input}")

    total_mb = os.path.getsize(args.input) / MB
    print(f"Input: {args.input}  ({total_mb:.2f} MB)")
    print(f"Max per part: {args.max_mb} MB\n")

    created = split_pdf(args.input, args.max_mb, args.output_dir)
    print(f"\nDone. Created {len(created)} file(s).")


if __name__ == "__main__":
    main()
