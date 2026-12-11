# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl).

import logging

from odoo import fields, models
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


class ResCompany(models.Model):
    _inherit = "res.company"

    nodica_py_certificate = fields.Binary("Certificado PKCS12 (.pfx)")
    nodica_py_certificate_filename = fields.Char()
    nodica_py_certificate_password = fields.Char("Contraseña del Certificado")
    nodica_py_certificate_expiry = fields.Date("Expiración", readonly=True)

    def _get_pkcs12_data(self):
        """Return (cert_bytes, password) for SIFEN mTLS."""
        self.ensure_one()
        if not self.nodica_py_certificate:
            raise UserError(
                self.env._(
                    "Configure el certificado PKCS12 en la empresa %s", self.name
                )
            )
        cert_bytes = self.nodica_py_certificate.content
        return cert_bytes, self.nodica_py_certificate_password or ""
