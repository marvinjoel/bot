from typing import Dict, List
import xmlrpc.client
from .config import OdooConfig


class OdooRepository:
    def __init__(self, config: OdooConfig):
        self.url = config.url
        self.db = config.db
        self.username = config.username
        self.password = config.password
        self.models = None
        self.uid = None
        self._connect()

    def _connect(self):
        try:
            common = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/common')
            self.uid = common.authenticate(self.db, self.username, self.password, {})
            self.models = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/object')
        except Exception as e:
            raise Exception(f"Error de conexión a Odoo: {str(e)}")

    def find_product_by_code(self, code: str) -> Dict:
        try:
            product_ids = self.models.execute_kw(
                self.db, self.uid, self.password, 'product.template', 'search',
                [[['default_code', '=', code.upper()], ['active', '=', True], ['sale_ok', '=', True]]]
            )
            if not product_ids:
                return None
            product = self.models.execute_kw(
                self.db, self.uid, self.password, 'product.template', 'read',
                [product_ids[0]], {'fields': ['name', 'qty_available', 'list_price', 'default_code']}
            )
            return product[0]
        except Exception as e:
            raise Exception(f"Error al consultar producto: {str(e)}")

    def create_sale_order(self, products: List[Dict], partner_id: int) -> Dict:
        try:
            order_id = self.models.execute_kw(
                self.db, self.uid, self.password, 'sale.order', 'create', [{
                    'partner_id': partner_id,
                    'order_line': [
                        (0, 0, {
                            'product_id': self._get_product_id(p['code']),
                            'product_uom_qty': p['quantity']
                        }) for p in products
                    ]
                }]
            )

            order_data = self.models.execute_kw(
                self.db, self.uid, self.password, 'sale.order', 'read',
                [order_id], {'fields': ['name', 'id']}
            )[0]

            link = self.models.execute_kw(
                self.db, self.uid, self.password, 'sale.order', 'generate_share_link', [[order_id]]
            )

            token = link.split("access_token=")[-1]

            order_data['access_token'] = token
            order_data['public_url'] = link

            print(f"✅ Cotización generada automáticamente: {order_data['name']}, enlace: {link}")
            return order_data

        except Exception as e:
            raise Exception(f"Error al crear cotización: {str(e)}")

    def _get_product_id(self, code: str) -> int:
        product_ids = self.models.execute_kw(
            self.db, self.uid, self.password, 'product.product', 'search',
            [[['default_code', '=', code]]], {'limit': 1}
        )
        if not product_ids:
            raise Exception(f"Producto con código {code} no encontrado.")
        return product_ids[0]