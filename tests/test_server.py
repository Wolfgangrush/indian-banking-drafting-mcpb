from __future__ import annotations

import subprocess
from pathlib import Path
from types import SimpleNamespace

from docx import Document
from docx.oxml.ns import qn

from server import main as server_main


def test_list_case_types_and_acronym_mapping() -> None:
    res = server_main.list_case_types()
    case_types = res["case_types"]
    assert len(case_types) == 10
    assert set(res["descriptions"]) == set(case_types)

    acronyms = res["acronym_to_case_type"]
    assert len(acronyms) > 0
    assert set(acronyms.values()) == set(case_types)


def test_get_case_type_format_valid_and_invalid() -> None:
    for ct in server_main.CASE_TYPES:
        out = server_main.get_case_type_format(ct)
        assert not out.startswith("Error:")
        assert f"# Case-type skill: {ct}" in out

    err = server_main.get_case_type_format("non-existent-case")
    assert err.startswith("Error: unknown case_type")


def test_get_agent_instructions_and_pleading_base() -> None:
    assert server_main.get_agent_instructions() == server_main.FULL_ORCHESTRATION_SCRIPT
    assert server_main.get_agent_instructions("full") == server_main.FULL_ORCHESTRATION_SCRIPT

    for agent in server_main.AGENT_NAMES:
        out = server_main.get_agent_instructions(agent)
        assert not out.startswith("Error:")
        assert "pair_md_to_docx.sh" not in out
        assert "${CLAUDE_PLUGIN_ROOT}" not in out
        assert "save_artifact" in out
        assert "save_draft_as_docx" in out

    assert "Reader STOPS" not in server_main.get_agent_instructions("reader")
    assert server_main.get_agent_instructions("unknown").startswith("Error: unknown agent_name")

    base = server_main.get_pleading_base()
    assert "_banking_drafting_base" in base
    assert "_drafting_common" in base
    assert "pair_md_to_docx.sh" not in base
    assert "${CLAUDE_PLUGIN_ROOT}" not in base


def test_create_case_folder(tmp_path: Path) -> None:
    res = server_main.create_case_folder("ni-act-138-complaint", base_dir=str(tmp_path))
    case_folder = Path(res["case_folder"])
    inputs_folder = Path(res["inputs_folder"])
    assert case_folder.is_dir()
    assert inputs_folder.is_dir()
    assert (case_folder / "README.md").is_file()
    assert res["case_type"] == "ni-act-138-complaint"

    err = server_main.create_case_folder("invalid-type", base_dir=str(tmp_path))
    assert "error" in err


def test_save_artifact_allows_md_and_rejects_docx_and_traversal(tmp_path: Path) -> None:
    created = server_main.create_case_folder("drt-original-application", base_dir=str(tmp_path))
    case_folder = created["case_folder"]

    for name in ("case-facts.md", "draft-v1.md", "final-draft.md", "inputs/source.txt"):
        res = server_main.save_artifact(case_folder, name, f"content for {name}")
        assert res["success"] is True
        assert (Path(case_folder) / name).read_text(encoding="utf-8") == f"content for {name}"

    for docx_name in ("draft-v1.docx", "draft-v2.docx", "final-draft.docx", "case-facts.docx"):
        res = server_main.save_artifact(case_folder, docx_name, "not a real docx")
        assert res["success"] is False

    for bad_path in ("../escape.md", "/tmp/abs.md", "script.py"):
        res = server_main.save_artifact(case_folder, bad_path, "bad")
        assert res["success"] is False

    missing = server_main.save_artifact(str(tmp_path / "does-not-exist"), "case-facts.md", "x")
    assert missing["success"] is False


def test_read_case_folder(tmp_path: Path, monkeypatch) -> None:
    (tmp_path / "facts.md").write_text("# Facts", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("Note 1", encoding="utf-8")
    (tmp_path / ".secret.txt").write_text("ignored", encoding="utf-8")
    (tmp_path / "image.png").write_bytes(b"PNG")
    (tmp_path / "sample.pdf").write_bytes(b"%PDF")
    (tmp_path / "sample.docx").write_bytes(b"PK")

    def fake_run(*args, **kwargs):
        raise FileNotFoundError("tool missing")

    monkeypatch.setattr(server_main.subprocess, "run", fake_run)

    res = server_main.read_case_folder(str(tmp_path))
    assert res["file_count"] == 4
    assert res["files"]["facts.md"] == "# Facts"
    assert res["files"]["notes.txt"] == "Note 1"
    assert ".secret.txt" not in res["files"]
    assert "pdftotext not installed" in res["files"]["sample.pdf"]
    assert "pandoc not installed" in res["files"]["sample.docx"]
    assert any("image.png" in w for w in res["warnings"])

    invalid = server_main.read_case_folder(str(tmp_path / "missing"))
    assert "error" in invalid
    assert invalid["file_count"] == 0


def test_save_draft_as_docx_runs_pandoc_and_fixes_tables(tmp_path: Path, monkeypatch) -> None:
    out_docx = tmp_path / "draft-v1.docx"
    captured_cmds: list[list[str]] = []

    def fake_run(cmd, capture_output=True, text=True, timeout=60):
        captured_cmds.append(cmd)
        out_file = Path(cmd[cmd.index("-o") + 1])
        doc = Document()
        table = doc.add_table(rows=2, cols=5)
        for i, header in enumerate(["Sr.No", "Annx", "Particulars", "Date", "Pgs"]):
            table.rows[0].cells[i].text = header
        doc.save(str(out_file))
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr(server_main.subprocess, "run", fake_run)

    res = server_main.save_draft_as_docx(
        "# Heading\n\n| Sr.No | Annx | Particulars | Date | Pgs |\n|---|---|---|---|---|\n",
        str(out_docx),
    )
    assert res["success"] is True
    assert res["tables_fixed"] == 1
    assert out_docx.is_file()
    assert not (tmp_path / ".draft-v1.tmp.md").exists()

    assert len(captured_cmds) == 1
    assert "--from=markdown+pipe_tables+raw_tex" in captured_cmds[0]
    ref_doc = server_main.PLEADING_BASE_DIR / "reference.docx"
    if ref_doc.exists():
        assert "--reference-doc" in captured_cmds[0]
        assert res["reference_docx_applied"] is True
    else:
        assert res["reference_docx_applied"] is False

    rendered = Document(str(out_docx))
    layouts = rendered.tables[0]._tbl.tblPr.findall(qn("w:tblLayout"))
    assert len(layouts) == 1
    assert layouts[0].get(qn("w:type")) == "fixed"
    assert rendered.tables[0].rows[0].cells[0].paragraphs[0].runs[0].bold is True


def test_save_draft_as_docx_handles_pandoc_errors(tmp_path: Path, monkeypatch) -> None:
    out_docx = tmp_path / "fail.docx"

    def raise_missing(*args, **kwargs):
        raise FileNotFoundError("pandoc")

    monkeypatch.setattr(server_main.subprocess, "run", raise_missing)
    res_missing = server_main.save_draft_as_docx("# Hi", str(out_docx))
    assert res_missing["success"] is False
    assert "pandoc not installed" in res_missing["error"]
    assert not (tmp_path / ".fail.tmp.md").exists()

    def return_fail(*args, **kwargs):
        return SimpleNamespace(returncode=1, stdout="", stderr="pandoc failed")

    monkeypatch.setattr(server_main.subprocess, "run", return_fail)
    res_fail = server_main.save_draft_as_docx("# Hi", str(out_docx))
    assert res_fail["success"] is False
    assert "pandoc failed" in res_fail["error"]

    def raise_timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="pandoc", timeout=60)

    monkeypatch.setattr(server_main.subprocess, "run", raise_timeout)
    res_timeout = server_main.save_draft_as_docx("# Hi", str(out_docx))
    assert res_timeout["success"] is False
    assert "timed out" in res_timeout["error"]
    assert not (tmp_path / ".fail.tmp.md").exists()
