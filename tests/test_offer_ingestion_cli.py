import json


def test_cli_preview_does_not_persist_and_save_does(tmp_path, capsys):
    from job_hunter.cli.app import main

    database = tmp_path / "ingestion-cli.sqlite3"

    assert main([
        "--database", str(database), "offer", "ingest-preview",
        "--text", "Job Title: Junior Python Developer\nRequired: Python",
    ]) == 0
    preview = json.loads(capsys.readouterr().out)
    assert preview["persisted"] is False
    assert preview["parsed"]["title"] == "Junior Python Developer"

    assert main([
        "--database", str(database), "offer", "ingest-save",
        "--text", "Job Title: Junior Python Developer\nRequired: Python",
        "--url", "https://example.com/jobs/1",
    ]) == 0
    imported = json.loads(capsys.readouterr().out)
    assert imported["persisted"] is True

    assert main(["--database", str(database), "offer", "list"]) == 0
    offers = json.loads(capsys.readouterr().out)
    assert len(offers) == 1
