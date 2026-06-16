import argparse
import csv
from pathlib import Path


def split_csv(input_path: Path, rows_per_file: int, output_dir: Path) -> int:
    output_dir.mkdir(parents=True, exist_ok=True)

    with input_path.open("r", newline="", encoding="utf-8") as source:
        reader = csv.reader(source)
        header = next(reader, None)
        if header is None:
            raise ValueError("CSV file is empty.")

        file_index = 1
        rows_written = 0
        writer = None
        output_file = None
        files_created = 0

        def open_next_file() -> None:
            nonlocal writer, output_file, file_index, rows_written, files_created
            if output_file is not None:
                output_file.close()

            output_name = f"{input_path.stem}_part_{file_index:03d}{input_path.suffix}"
            output_path = output_dir / output_name
            output_file = output_path.open("w", newline="", encoding="utf-8")
            writer = csv.writer(output_file)
            writer.writerow(header)
            file_index += 1
            rows_written = 0
            files_created += 1

        open_next_file()

        for row in reader:
            if rows_written >= rows_per_file:
                open_next_file()

            writer.writerow(row)
            rows_written += 1

        if output_file is not None:
            output_file.close()

    return files_created


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Split a large CSV file into smaller files with a fixed number of rows."
    )
    parser.add_argument("input", type=Path, help="Path to the source CSV file")
    parser.add_argument(
        "rows",
        type=int,
        help="Maximum number of data rows per output file (header is not counted)",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=None,
        help="Directory for output files (default: <input_name>_parts next to the source file)",
    )

    args = parser.parse_args()

    if not args.input.is_file():
        parser.error(f"File not found: {args.input}")

    if args.rows <= 0:
        parser.error("Number of rows must be greater than 0.")

    output_dir = args.output_dir or args.input.parent / f"{args.input.stem}_parts"
    files_created = split_csv(args.input, args.rows, output_dir)

    print(f"Done. Created {files_created} file(s) in: {output_dir}")


if __name__ == "__main__":
    main()
