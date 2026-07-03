# PDF Splitter

A small CLI tool that splits a PDF into multiple parts, each under a maximum size in MB. Built with [uv](https://docs.astral.sh/uv/).

Pages are accumulated into a part until adding the next page would exceed the target size, then a new part is started. For example, a 15 MB PDF with a limit of `10` becomes roughly a 10 MB part plus a ~5 MB remainder.

> **Note:** PDFs can only be split at page boundaries. If a single page is larger than the limit, it becomes its own part and cannot be split further.

## Prerequisites

Install [uv](https://docs.astral.sh/uv/) (`brew install uv`).

```bash
uv sync
```

## Usage

```bash
uv run pdfsplit <PDF_PATH> <MAX_MB> [-o OUTPUT_DIR]
```

### Examples

```bash
# Split into parts of at most 10 MB (output goes next to the input file)
uv run pdfsplit ~/Desktop/sample.pdf 10

# Specify an output directory
uv run pdfsplit ~/Desktop/sample.pdf 10 -o ~/Desktop/output
```

Output files are named `original_part01.pdf`, `original_part02.pdf`, and so on.

## Install globally (optional)

Install as a tool to run `pdfsplit` without `uv run`:

```bash
uv tool install .
pdfsplit ~/Desktop/sample.pdf 10
```

## License

MIT
