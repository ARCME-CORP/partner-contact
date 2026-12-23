# Copyright 2026 ARCME
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from odoo import api, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    @api.model
    def _view_get_address(self, arch):
        arch = super()._view_get_address(arch)
        if self._context.get("no_address_format"):
            return arch
        for address_node in arch.xpath("//div[hasclass('o_address_format')]"):
            country_node = address_node.find(".//div[@name='partner_address_country']")
            if country_node is None:
                country_node = address_node.find(".//field[@name='country_id']")
            raw_nodes = (
                country_node,
                address_node.find(".//field[@name='state_id']"),
                address_node.find(".//field[@name='city_id']"),
                address_node.find(".//field[@name='city']"),
                address_node.find(".//field[@name='zip']"),
            )
            ordered_nodes = [
                n for n in raw_nodes if n is not None and n.getparent() is address_node
            ]
            if len(ordered_nodes) < 2:
                continue
            insert_pos = min(address_node.index(n) for n in ordered_nodes)
            address_node.insert(insert_pos, ordered_nodes[0])
            prev = ordered_nodes[0]
            for node in ordered_nodes[1:]:
                prev.addnext(node)
                prev = node
        return arch
