# Copyright 2026 ARCME
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from lxml import etree

from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestPartnerAddressOrder(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Partner = cls.env["res.partner"]
        cls.has_city_id = "city_id" in cls.Partner._fields

    def _extract_order(self, address_node):
        names = []
        for child in address_node:
            if child.tag == "div" and child.get("name") == "partner_address_country":
                if child.find(".//field[@name='country_id']") is not None:
                    names.append("country_id")
            elif child.tag == "field" and child.get("name") in (
                "country_id",
                "state_id",
                "city_id",
                "city",
                "zip",
            ):
                names.append(child.get("name"))
        return names

    def _expected_order(self, address_node):
        present = {n for n in self._extract_order(address_node)}
        return [
            f
            for f in ("country_id", "state_id", "city_id", "city", "zip")
            if f in present
        ]

    def test_partner_form_address_order(self):
        view = self.Partner.get_view(
            view_id=self.env.ref("base.view_partner_form").id, view_type="form"
        )
        tree = etree.fromstring(view["arch"])
        blocks = tree.xpath("//div[hasclass('o_address_format')]")
        self.assertGreaterEqual(len(blocks), 2)
        for block in blocks:
            order = self._extract_order(block)
            self.assertEqual(order, self._expected_order(block))
            self.assertEqual(order[0], "country_id")
            self.assertEqual(order[1], "state_id")
            if self.has_city_id:
                self.assertIn("city_id", order)
                self.assertLess(order.index("state_id"), order.index("city_id"))
                self.assertLess(order.index("city_id"), order.index("city"))
            else:
                self.assertLess(order.index("state_id"), order.index("city"))

    def test_partner_address_form_order(self):
        view = self.Partner.get_view(
            view_id=self.env.ref("base.view_partner_address_form").id, view_type="form"
        )
        tree = etree.fromstring(view["arch"])
        blocks = tree.xpath("//div[hasclass('o_address_format')]")
        self.assertTrue(blocks)
        for block in blocks:
            order = self._extract_order(block)
            self.assertEqual(order, ["country_id", "state_id", "city", "zip"])

    def test_address_format_override(self):
        country = self.env.company.country_id
        if not country:
            country = self.env.ref("base.us")
            self.env.company.country_id = country
        country.address_format = (
            "%(street)s\n%(zip)s %(city)s\n%(state_name)s\n%(country_name)s"
        )
        view = self.Partner.get_view(
            view_id=self.env.ref("base.view_partner_form").id, view_type="form"
        )
        tree = etree.fromstring(view["arch"])
        for block in tree.xpath("//div[hasclass('o_address_format')]"):
            order = self._extract_order(block)
            self.assertEqual(order, self._expected_order(block))
            self.assertEqual(order[0], "country_id")

    def test_no_address_format_context(self):
        view = self.Partner.with_context(no_address_format=True).get_view(
            view_id=self.env.ref("base.view_partner_address_form").id, view_type="form"
        )
        tree = etree.fromstring(view["arch"])
        block = tree.xpath("//div[hasclass('o_address_format')]")[0]
        order = self._extract_order(block)
        self.assertLess(order.index("city"), order.index("country_id"))

    def test_custom_address_view_id(self):
        country = self.env.company.country_id
        if not country:
            country = self.env.ref("base.us")
            self.env.company.country_id = country
        custom_view = self.env["ir.ui.view"].create(
            {
                "name": "test.custom.address.view",
                "model": "res.partner",
                "type": "form",
                "arch": (
                    "<form><div class='o_address_format'>"
                    "<field name='city'/>"
                    "<field name='state_id'/>"
                    "<field name='zip'/>"
                    "<field name='country_id'/>"
                    "</div></form>"
                ),
            }
        )
        country.address_view_id = custom_view
        view = self.Partner.get_view(
            view_id=self.env.ref("base.view_partner_address_form").id, view_type="form"
        )
        tree = etree.fromstring(view["arch"])
        block = tree.xpath("//div[hasclass('o_address_format')]")[0]
        self.assertEqual(
            self._extract_order(block),
            ["country_id", "state_id", "city", "zip"],
        )

    def test_empty_address_node_noop(self):
        arch = etree.fromstring("<form><div class='o_address_format'/></form>")
        result = self.Partner._view_get_address(arch)
        self.assertEqual(
            etree.tostring(result, encoding="unicode"),
            '<form><div class="o_address_format"/></form>',
        )
