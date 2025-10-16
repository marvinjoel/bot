from typing import Dict, List, Optional
from actions.config import OdooConfig
from actions.repository import OdooRepository


class ProductService:
    def __init__(self, repository: OdooRepository):
        self.repository = repository

    def consult_product(self, product_code: str) -> Optional[Dict]:
        return self.repository.find_product_by_code(product_code)

    def create_quote(self, products: List[Dict], partner_id: int) -> Dict:
        return self.repository.create_sale_order(products, partner_id)


def create_product_service() -> ProductService:
    config = OdooConfig()
    repository = OdooRepository(config)
    return ProductService(repository)