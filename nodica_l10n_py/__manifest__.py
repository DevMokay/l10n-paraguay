# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl).
# Generado por tools/armar_nodica_l10n_py.py a partir de OCA l10n-paraguay 20.0.
{
    'name': 'Paraguay - Contabilidad y Factura Electrónica (Nodica)',
    'version': '20.0.0.1.0',
    'category': 'Accounting/Localizations/Account Charts',
    'countries': ['py'],
    'summary': 'Localización paraguaya completa con factura electrónica, basada en OCA l10n-paraguay',
    'author': 'Nodica, basado en KMEE / Odoo Community Association (OCA)',
    'license': 'LGPL-3',
    'depends': ['account', 'product', 'contacts', 'base_address_extended', 'l10n_latam_invoice_document'],
    'external_dependencies': {'python': ['cryptography', 'num2words', 'pykude', 'python-stdnum', 'qrcode', 'requests', 'sifen', 'xsdata']},
    'data': ['base/views/res_partner_address_view.xml', 'base/views/nodica_py_neighborhood_views.xml', 'base/data/res_country_data.xml', 'base/data/res_country_state_data.xml', 'base/data/res_city_data.xml', 'base/data/nodica_py_neighborhood_data.xml', 'base/security/ir.access.csv', 'account/data/l10n_latam_document_type_data.xml', 'account/data/nodica_py_authorization_sequence.xml', 'account/views/nodica_py_authorization_views.xml', 'account/views/account_journal_views.xml', 'account/views/account_move_views.xml', 'account/security/ir.access.csv', 'account/views/account_tax_views.xml', 'edi/security/nodica_py_edi_security.xml', 'edi/data/nodica_py_edi_document_types.xml', 'edi/data/ir_cron_data.xml', 'edi/views/res_company_views.xml', 'edi/views/account_move_views.xml', 'edi/views/product_template_views.xml', 'edi/views/nodica_py_edi_log_views.xml', 'edi/views/nodica_py_associated_document_views.xml', 'edi/views/nodica_py_number_inutilization_views.xml', 'edi/views/nodica_py_transport_views.xml', 'edi/wizard/account_move_send_edi_views.xml', 'edi/wizard/nodica_py_edi_cancel_wizard_views.xml', 'edi/report/kude_report_template.xml', 'edi/report/kude_report.xml', 'edi/views/nodica_py_edi_menu.xml', 'edi/views/edi_connector_views.xml', 'edi/security/ir.access.csv', 'sifen/views/edi_connector_views.xml', 'sifen/views/res_company_views.xml'],
    'installable': True,
    'auto_install': ['account'],
    'application': False,
}
