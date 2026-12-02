#!/usr/bin/env python
# -*- coding: utf-8 -*-
# Copyright (C) 2007-2010 Søren Roug, European Environment Agency
#
# This is free software.  You may redistribute it under the terms
# of the Apache license and the GNU General Public License Version
# 2 or at your option any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public
# License along with this program; if not, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301  USA
#
# Contributor(s):
#

import io
import unittest, os, zipfile, re
from odf.opendocument import OpenDocumentChart, OpenDocumentText, load
from odf import chart, draw, table
from elementparser import ElementParser

def _getxmlpart(odffile, xmlfile):
    """ Get the content out of the ODT file"""
    z = zipfile.ZipFile(odffile)
    content = z.read(xmlfile)
    z.close()
    return content

def element_has_attributes(s, tag, attribs):
    """
    checks that at least one of elements in an XML string with a given tag
    has the requested attributes, independently of their order
    @param s: an XML string
    @param tag a tag
    @param attributes an attribute string; attributes are separated by spaces
    @return True if attributes are there, independently of their order
    """
    pattern=re.compile(r'<'+tag+' [^>]*/?>')
    found=pattern.findall(s)
    if not found:
        return False
    # removes parts of the string which are not attributes
    found1=map(lambda s: s.replace('<'+tag+' ', '').replace('/>','').replace('>',''), found)
    attribPattern=re.compile(r'[-a-z0-9:]*="[^"]*"')
    foundAttribMap = map(lambda s: attribPattern.findall(s), found1)
    attribs=attribPattern.findall(attribs)
    for foundAttribs in foundAttribMap:
        if set(foundAttribs) == set(attribs):
            return True
    return False


class TestUnicode(unittest.TestCase):

    def setUp(self):
        self.textdoc = OpenDocumentText()
        self.saved = False

    def tearDown(self):
        if self.saved:
            os.unlink("TEST.odt")

    def test_subobject(self):
        df = draw.Frame(width="476pt", height="404pt", anchortype="paragraph")
        self.textdoc.text.addElement(df)

        subdoc = OpenDocumentText()
        # Here we add the subdocument to the main document. We get back a reference
        # to use in the href.
        subloc = self.textdoc.addObject(subdoc)
        self.assertEqual(subloc,'./Object 1')
        do = draw.Object(href=subloc)
        df.addElement(do)

        subsubdoc = OpenDocumentText()
        subsubloc = subdoc.addObject(subsubdoc)
        self.assertEqual(subsubloc,'./Object 1/Object 1')

        c = self.textdoc.contentxml() # contentxml() is supposed to yeld a bytes
        c.index(b'<office:body><office:text><draw:frame ')
        e = ElementParser(c.decode("utf-8"), u'draw:frame')
#       e = ElementParser('<draw:frame svg:width="476pt" text:anchor-type="paragraph" svg:height="404pt">')
        self.assertTrue(e.has_value(u'svg:width',"476pt"))
        self.assertTrue(e.has_value(u'svg:height',"404pt"))
        self.assertTrue(e.has_value(u'text:anchor-type',"paragraph"))
        self.assertFalse(e.has_value(u'svg:height',"476pt"))
        c.index(b'<draw:object xlink:href="./Object 1"/></draw:frame></office:text></office:body>')
        c.index(b'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0"')
        self.textdoc.save(u"TEST.odt")
        self.saved = True
        m = _getxmlpart(u"TEST.odt", u"META-INF/manifest.xml").decode('utf-8')
        assert(element_has_attributes(m, u'manifest:file-entry', u'manifest:media-type="application/vnd.oasis.opendocument.text" manifest:full-path="/"'))
        assert(element_has_attributes(m, u'manifest:file-entry', u'manifest:media-type="application/vnd.oasis.opendocument.text" manifest:full-path="/"'))
        assert(element_has_attributes(m, u'manifest:file-entry', u'manifest:media-type="text/xml" manifest:full-path="content.xml"'))
        assert(element_has_attributes(m, u'manifest:file-entry', u'manifest:media-type="text/xml" manifest:full-path="meta.xml"'))
        assert(element_has_attributes(m, u'manifest:file-entry', u'manifest:media-type="application/vnd.oasis.opendocument.text" manifest:full-path="Object 1/"'))
        assert(element_has_attributes(m, u'manifest:file-entry', u'manifest:media-type="text/xml" manifest:full-path="Object 1/styles.xml"'))
        assert(element_has_attributes(m, u'manifest:file-entry', u'manifest:media-type="text/xml" manifest:full-path="Object 1/content.xml"'))
        assert(element_has_attributes(m, u'manifest:file-entry', u'manifest:media-type="application/vnd.oasis.opendocument.text" manifest:full-path="Object 1/Object 1/"'))
        assert(element_has_attributes(m, u'manifest:file-entry', u'manifest:media-type="text/xml" manifest:full-path="Object 1/Object 1/styles.xml"'))
        assert(element_has_attributes(m, u'manifest:file-entry', u'manifest:media-type="text/xml" manifest:full-path="Object 1/Object 1/content.xml"'))

    def test_preserve_subobject_folders_on_roundtrip(self):
        """ Subobjects must keep their folder names when manifest order differs """
        doc = OpenDocumentText()
        for label in (u"ChartA", u"ChartB"):
            subdoc = OpenDocumentChart()
            ch = chart.Chart(attributes={"class": "chart:bar"})
            ch.addElement(table.Table(name=label))
            subdoc.chart.addElement(ch)
            loc = doc.addObject(subdoc)
            df = draw.Frame(width="10cm", height="8cm", anchortype="paragraph")
            df.addElement(draw.Object(href=loc))
            doc.text.addElement(df)

        buf1 = io.BytesIO()
        doc.save(buf1)
        buf1.seek(0)

        # Rewrite manifest.xml so Object 2/ appears before Object 1/
        buf_reordered = io.BytesIO()
        with zipfile.ZipFile(buf1, "r") as zin, zipfile.ZipFile(buf_reordered, "w") as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename == "META-INF/manifest.xml":
                    manifest_text = data.decode("utf-8")
                    obj1 = '<manifest:file-entry manifest:full-path="Object 1/" manifest:media-type="application/vnd.oasis.opendocument.chart"/>'
                    obj2 = '<manifest:file-entry manifest:full-path="Object 2/" manifest:media-type="application/vnd.oasis.opendocument.chart"/>'
                    self.assertIn(obj1, manifest_text)
                    self.assertIn(obj2, manifest_text)
                    manifest_text = manifest_text.replace(obj1, "__OBJ2__").replace(obj2, obj1).replace("__OBJ2__", obj2)
                    data = manifest_text.encode("utf-8")
                zout.writestr(item, data)

        buf_reordered.seek(0)
        reloaded = load(buf_reordered)
        buf2 = io.BytesIO()
        reloaded.save(buf2)
        buf2.seek(0)

        with zipfile.ZipFile(buf2, "r") as zfinal:
            obj1_xml = zfinal.read("Object 1/content.xml").decode("utf-8")
            obj2_xml = zfinal.read("Object 2/content.xml").decode("utf-8")
            self.assertIn(u'table:name="ChartA"', obj1_xml)
            self.assertIn(u'table:name="ChartB"', obj2_xml)

    def test_custom_objectname_and_high_index(self):
        """ Custom objectname and Object 100+ folders are preserved on save/load """
        doc = OpenDocumentText()
        subdoc = OpenDocumentChart()
        ch = chart.Chart(attributes={"class": "chart:bar"})
        ch.addElement(table.Table(name=u"Chart100"))
        subdoc.chart.addElement(ch)
        loc = doc.addObject(subdoc, u"/Object 100")
        self.assertEqual(u"./Object 100", loc)
        df = draw.Frame(width="10cm", height="8cm", anchortype="paragraph")
        df.addElement(draw.Object(href=loc))
        doc.text.addElement(df)

        buf = io.BytesIO()
        doc.save(buf)
        buf.seek(0)

        with zipfile.ZipFile(buf, "r") as zf:
            self.assertIn("Object 100/content.xml", zf.namelist())
            self.assertIn(u'table:name="Chart100"', zf.read("Object 100/content.xml").decode("utf-8"))

        reloaded = load(buf)
        self.assertEqual(1, len(reloaded.childobjects))
        self.assertEqual(u"/Object 100", reloaded.childobjects[0].folder)

    def test_add_object_avoids_existing_folder_collision(self):
        """ Adding a subobject when existing objects are non-sequential avoids collision """
        doc = OpenDocumentText()
        first = OpenDocumentChart()
        doc.addObject(first, u"/Object 2")
        second = OpenDocumentChart()
        loc = doc.addObject(second)
        self.assertNotEqual(u"./Object 2", loc)
        self.assertEqual(u"./Object 3", loc)

if __name__ == '__main__':
    unittest.main()
