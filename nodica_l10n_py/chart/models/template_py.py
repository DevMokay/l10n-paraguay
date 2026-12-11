# Part of the Paraguayan localization. See LICENSE file for full copyright
# and licensing details.
from odoo import models

from odoo.addons.account.models.chart_template import template


class AccountChartTemplate(models.AbstractModel):
    _inherit = "account.chart.template"

    def _select_chart_template(self, country=None):
        """Para Paraguay, poner primero el plan py_nodica.

        Si otro plan paraguayo está disponible (p. ej. el l10n_py de OCA en el
        mismo addons path), Odoo los ordena por nombre de módulo y elegiría ese.
        """
        res = super()._select_chart_template(country=country)
        country = country if country is not None else self.env.company.country_id
        if country and country.code == "PY":
            for i, (code, _name) in enumerate(res):
                if code == "py_nodica":
                    res.insert(0, res.pop(i))
                    break
        return res

    @template("py_nodica")
    def _get_py_template_data(self):
        return {
            "name": self.env._(
                "Plan de Cuentas - Paraguay (Resolución General N° 49/14)"
            ),
            "code_digits": "6",
        }

    @template("py_nodica", "res.company")
    def _get_py_res_company(self):
        return {
            self.env.company.id: {
                "account_fiscal_country_id": "base.py",
                "receivable_account_id": "account_py_301",
                "payable_account_id": "account_py_2001",
                "expense_account_id": "account_py_50101_expense",
                "income_account_id": "account_py_40101_income",
                "bank_account_code_prefix": "1.01.01.04",
                "cash_account_code_prefix": "1.01.01.02",
                "transfer_account_code_prefix": "1.01.01.03",
                "account_default_pos_receivable_account_id": "account_py_301",
                "income_currency_exchange_account_id": "account_py_805_income",
                "expense_currency_exchange_account_id": "account_py_1304_expense",
                "default_cash_difference_income_account_id": "account_py_802_income",
                "default_cash_difference_expense_account_id": (
                    "account_py_1116_expense"
                ),
                "account_journal_suspense_account_id": "account_py_103",
                "account_sale_tax_id": "py_tax_vat_10_ventas",
                "account_purchase_tax_id": "py_tax_vat_10_compras",
            },
        }
