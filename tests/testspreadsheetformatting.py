#!/usr/bin/env python
# -*- coding: utf-8 -*-
# Distributed under the same Apache and GPL licenses as odfpy.

"""Keep the spreadsheet formatting example runnable and round-trip its output."""

import os
import runpy
import tempfile
import unittest

from odf.opendocument import load
from odf.style import ParagraphProperties, Style, TableCellProperties
from odf.table import CoveredTableCell, Table, TableCell, TableColumn, TableRow
from odf.text import P


class TestSpreadsheetFormatting(unittest.TestCase):

    def test_example_round_trip(self):
        example = os.path.join(os.path.dirname(__file__), "..", "examples",
                               "spreadsheet-formatting.py")
        create = runpy.run_path(example)["create_spreadsheet"]
        descriptor, filename = tempfile.mkstemp(suffix=".ods")
        os.close(descriptor)
        try:
            create(filename)
            document = load(filename)
        finally:
            os.unlink(filename)

        table = document.spreadsheet.getElementsByType(Table)[0]
        column = table.getElementsByType(TableColumn)[0]
        self.assertEqual(column.getAttribute("numbercolumnsrepeated"), "2")
        rows = table.getElementsByType(TableRow)
        self.assertEqual(len(rows), 3)
        self.assertEqual(table.getAttribute("name"), "Example")
        heading = rows[0].getElementsByType(TableCell)[0]
        self.assertEqual(heading.getAttribute("numbercolumnsspanned"), "2")
        self.assertEqual(len(rows[0].getElementsByType(CoveredTableCell)), 1)
        paragraph = heading.getElementsByType(P)[0]
        self.assertEqual(str(paragraph), "Quarterly total")

        styles = {style.getAttribute("name"): style
                  for style in document.automaticstyles.getElementsByType(Style)}
        border = styles[heading.getAttribute("stylename")]
        self.assertEqual(border.getElementsByType(TableCellProperties)[0]
                         .getAttribute("border"), "0.74pt solid #808080")
        alignment = styles[paragraph.getAttribute("stylename")]
        self.assertEqual(alignment.getElementsByType(ParagraphProperties)[0]
                         .getAttribute("textalign"), "center")

        values = rows[1].getElementsByType(TableCell)
        self.assertEqual([cell.getAttribute("value") for cell in values], ["10", "20"])
        total = rows[2].getElementsByType(TableCell)[1]
        self.assertEqual(total.getAttribute("formula"), "of:=SUM([.A2:.B2])")
        self.assertEqual(total.getAttribute("value"), "30")
        self.assertEqual(str(total.getElementsByType(P)[0]), "30")


if __name__ == "__main__":
    unittest.main()
