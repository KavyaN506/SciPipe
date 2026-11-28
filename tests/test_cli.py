import pytest

from scipipe.cli import main


def test_cli_runs_pipeline(capsys):
    exit_code = main([
        "run",
        "--config",
        "configs/pipeline.yaml",
    ])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Input rows: 5" in captured.out
    assert "Rows after processing: 5" in captured.out
    assert "Processed dataset:" in captured.out
    assert "Validation report:" in captured.out
    assert "Statistics report:" in captured.out
    assert "Validation: PASSED" in captured.out


def test_cli_requires_command():
    with pytest.raises(SystemExit) as exc_info:
        main([])

    assert exc_info.value.code == 2
