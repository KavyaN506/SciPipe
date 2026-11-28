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
        help="Run the scientific data processing pipeline",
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

            input_rows = metadata.get(
                "row_count",
                metadata.get("entry_count", len(dataframe)),
            )

            input_columns = metadata.get(
                "column_count",
                len(dataframe.columns),
            )

            processed_rows = len(dataframe)
            processed_columns = len(dataframe.columns)

            print("\nSciPipe Pipeline Summary")
            print("=======================")
            print(f"Input format: {metadata['format']}")

            if metadata["format"] == "root":
                print(f"ROOT tree: {metadata['tree_name']}")

            print(f"Input rows: {input_rows}")
            print(f"Input columns: {input_columns}")
            print(f"Rows after processing: {processed_rows}")
            print(f"Columns after processing: {processed_columns}")

            print(
                f"Validation: "
                f"{'PASSED' if validation['valid'] else 'FAILED'}"
            )

            print(f"Processed dataset: {result['output_path']}")
            print(f"Validation report: {result['report_path']}")
            print(f"Statistics report: {result['statistics_path']}")
            database_result = result["database"]

            if database_result["enabled"]:
                print(
                    "Database persistence: "
                    f"{'SAVED' if database_result['saved'] else 'NOT SAVED'}"
                )

                if database_result["saved"]:
                    print(
                        f"Database run ID: {database_result['run_id']}"
                    )
            else:
                print("Database persistence: DISABLED")
            if validation["errors"]:
                print("\nValidation errors:")
                for error in validation["errors"]:
                    print(f"- {error}")

            if not validation["valid"]:
                return 1

            logging.info("Pipeline completed successfully")
            return 0

        except Exception as error:
            print(
                f"SciPipe failed: {error}",
                file=sys.stderr,
            )
            return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
