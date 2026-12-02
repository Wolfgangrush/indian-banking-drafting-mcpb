from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

BUNDLE_ROOT = Path(__file__).resolve().parent.parent
FIX_SCRIPT = BUNDLE_ROOT / "skills" / "_banking_drafting_base" / "fix_docx_tables.py"


def _load_fix_module():
    spec = importlib.util.spec_from_file_location("fix_docx_tables", FIX_SCRIPT)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_fix_docx_applies_profiles_and_header_formatting(tmp_path: Path) -> None:
    mod = _load_fix_module()
    docx_path = tmp_path / "tables.docx"
    doc = Document()

    for n_cols in (5, 4, 3, 2):
        table = doc.add_table(rows=2, cols=n_cols)
        for idx in range(n_cols):
            table.rows[0].cells[idx].text = f"H{idx + 1}"
            table.rows[1].cells[idx].text = f"Val{idx + 1}"
    doc.save(str(docx_path))

    fixed_count = mod.fix_docx(docx_path)
    assert fixed_count == 4

    out_doc = Document(str(docx_path))
    assert len(out_doc.tables) == 4

    for table, n_cols in zip(out_doc.tables, (5, 4, 3, 2), strict=True):
        tbl_pr = table._tbl.tblPr
        layouts = tbl_pr.findall(qn("w:tblLayout"))
        assert len(layouts) == 1
        assert layouts[0].get(qn("w:type")) == "fixed"

        tbl_grid = table._tbl.find(qn("w:tblGrid"))
        assert tbl_grid is not None
        grid_cols = tbl_grid.findall(qn("w:gridCol"))
        assert len(grid_cols) == n_cols
        expected_twips = [
            str(int((mod.USABLE_WIDTH_CM * p / 100) * 567))
            for p in mod.PROFILES[n_cols]
        ]
        assert [gc.get(qn("w:w")) for gc in grid_cols] == expected_twips

        for cell in table.rows[0].cells:
            for para in cell.paragraphs:
                assert para.alignment == WD_ALIGN_PARAGRAPH.CENTER
                assert para.paragraph_format.first_line_indent == 0
                for run in para.runs:
                    assert run.bold is True


def test_fix_docx_cli_overwrites_in_place(tmp_path: Path, monkeypatch) -> None:
    mod = _load_fix_module()
    docx_path = tmp_path / "cli.docx"
    doc = Document()
    table = doc.add_table(rows=2, cols=5)
    table.rows[0].cells[0].text = "Sr.No"
    doc.save(str(docx_path))

    monkeypatch.setattr(sys, "argv", ["fix_docx_tables.py", str(docx_path)])
    mod.main()

    out_doc = Document(str(docx_path))
    layouts = out_doc.tables[0]._tbl.tblPr.findall(qn("w:tblLayout"))
    assert len(layouts) == 1
    assert layouts[0].get(qn("w:type")) == "fixed"
