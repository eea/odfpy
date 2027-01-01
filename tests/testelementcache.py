#!/usr/bin/env python
# -*- coding: utf-8 -*-

import unittest
from odf.opendocument import OpenDocumentSpreadsheet
from odf.table import Table, TableCell, TableRow
from odf.text import P


class TestElementCache(unittest.TestCase):

    def setUp(self):
        self.doc = OpenDocumentSpreadsheet()
        self.table = Table(name=u"Sheet1", parent=self.doc.spreadsheet)
        self.rows = []
        for number in range(4):
            row = TableRow(parent=self.table)
            cell = TableCell(parent=row)
            P(text=str(number), parent=cell)
            self.rows.append(row)

    def texts(self):
        return [str(p) for p in self.doc.getElementsByType(P)]

    def test_remove_while_iterating(self):
        """ Every row can be removed while looping over the result """
        for row in self.doc.getElementsByType(TableRow):
            self.table.removeChild(row)
        self.assertEqual([], self.doc.getElementsByType(TableRow))
        self.assertEqual([], self.doc.getElementsByType(TableCell))
        self.assertEqual([], self.texts())

    def test_order_after_moving_a_row(self):
        """ A row that is added again comes last, like in the table """
        self.table.addElement(self.rows[1])
        self.assertEqual([u"0", u"2", u"3", u"1"], self.texts())
        self.table.removeChild(self.rows[2])
        self.assertEqual([u"0", u"3", u"1"], self.texts())


if __name__ == '__main__':
    unittest.main()
