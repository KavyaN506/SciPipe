
import argparse
import logging
import sys

from scipipe.pipeline import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    """Create the SciPipe command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="scipipe",
        description="Scientific Data Processing Pipeline",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    run_parser = subparsers.add_parser(
        "run",
        help="Run the data ingestion and validation pipeline",
    )

    run_parser.add_argument(
        "--config",
        required=True,
        help="Path to the pipeline YAML configuration",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """Execute the SciPipe command-line application."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "run":
        try:
            result = run_pipeline(args.config)

            metadata = result["metadata"]
            validation = result["validation"]
            dataframe = result["dataframe"]

            row_count = metadata.get(
                "row_count",
                metadata.get("entry_count", len(dataframe)),
            )
            column_count = metadata.get(
                "column_count",
                len(dataframe.columns),
            )

            print("\nSciPipe Pipeline Summary")
            print("-----------------------")
            print(f"Input format: {metadata['format']}")

            if metadata["format"] == "root":
                print(f"ROOT tree: {metadata['tree_name']}")

            print(f"Rows processed: {row_count}")
            print(f"Columns: {column_count}")
            print(
                f"Validation: "
                f"{'PASSED' if validation['valid'] else 'FAILED'}"
            )
            print(f"Report saved: {result['report_path']}")

            if validation["errors"]:
                print("\nValidation errors:")
                for error in validation["errors"]:
                    print(f"- {error}")

            if not validation["valid"]:
                return 1

            logging.info("Pipeline completed successfully")
            return 0

        except Exception as error:
            print(f"SciPipe failed: {error}", file=sys.stderr)
            return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

