#!/usr/bin/env python
# -*- coding: utf-8 -*-
# This example is distributed under the same Apache and GPL licenses as odfpy.

"""Create an ODS file with merged cells, borders, alignment, and a formula."""

from odf.opendocument import OpenDocumentSpreadsheet
from odf.style import ParagraphProperties, Style, TableCellProperties
from odf.table import CoveredTableCell, Table, TableCell, TableColumn, TableRow
from odf.text import P


def create_spreadsheet(filename):
    document = OpenDocumentSpreadsheet()

    # Borders belong to a table-cell style. Register the style before using it.
    bordered = Style(name="Bordered", family="table-cell")
    bordered.addElement(TableCellProperties(border="0.74pt solid #808080"))
    document.automaticstyles.addElement(bordered)

    # Text alignment belongs to a paragraph style, applied to the cell's P.
    centered = Style(name="Centered", family="paragraph")
    centered.addElement(ParagraphProperties(textalign="center"))
    document.automaticstyles.addElement(centered)

    table = Table(name="Example")
    document.spreadsheet.addElement(table)
    table.addElement(TableColumn(numbercolumnsrepeated=2))

    # Merge A1:B1. Every additional position in the span needs a covered cell.
    row = TableRow()
    table.addElement(row)
    heading = TableCell(stylename=bordered, valuetype="string",
                        numbercolumnsspanned=2)
    heading.addElement(P(stylename=centered, text="Quarterly total"))
    row.addElement(heading)
    row.addElement(CoveredTableCell())

    row = TableRow()
    table.addElement(row)
    for value in (10, 20):
        cell = TableCell(stylename=bordered, valuetype="float", value=value)
        cell.addElement(P(text=str(value)))
        row.addElement(cell)

    row = TableRow()
    table.addElement(row)
    label = TableCell(stylename=bordered, valuetype="string")
    label.addElement(P(text="Total"))
    row.addElement(label)

    # Store the formula together with its cached value and display text.
    total = TableCell(stylename=bordered, valuetype="float", value=30,
                      formula="of:=SUM([.A2:.B2])")
    total.addElement(P(text="30"))
    row.addElement(total)

    document.save(filename)


if __name__ == "__main__":
    create_spreadsheet("spreadsheet-formatting.ods")
