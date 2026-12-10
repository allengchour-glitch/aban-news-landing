"""Alle zugelassenen Dokumente inklusive der inneren Bulk-Abfragen."""

import json
import re
from types import MappingProxyType

API_VERSION = "2026-10"
BULK_ID = re.compile(r"gid://shopify/BulkOperation/[1-9][0-9]*")

_PRODUCTS = """
{
  products(query: "status:active") {
    edges { node {
      id handle title vendor productType status tags onlineStoreUrl
      featuredMedia { preview { image { url altText } } }
      variants { edges { node {
        id sku barcode price inventoryQuantity inventoryPolicy availableForSale
        inventoryItem { tracked unitCost { amount currencyCode } }
      } } }
    } }
  }
}
"""
_ORDERS = """
{
  orders {
    edges { node {
      id createdAt cancelledAt test displayFinancialStatus
      currentTotalPriceSet { shopMoney { amount currencyCode } }
      customer { id }
      lineItems { edges { node { quantity product { id } variant { id } } } }
    } }
  }
}
"""


def _bulk_document(inner: str) -> str:
    return (
        "mutation StartBulk { bulkOperationRunQuery(query: "
        + json.dumps(inner)
        + ") { bulkOperation { id } userErrors { code } } }"
    )


_DOCUMENTS = MappingProxyType(
    {
        "shop_identity": "query ShopIdentity { shop { primaryDomain { host } currencyCode } }",
        "bulk_products": _bulk_document(_PRODUCTS),
        "bulk_orders": _bulk_document(_ORDERS),
        "bulk_status": """
        query BulkStatus($id: ID!) {
          node(id: $id) { ... on BulkOperation { id status errorCode url objectCount } }
        }
    """,
    }
)


def allowed_operation(name: str) -> str:
    try:
        return _DOCUMENTS[name]
    except KeyError:
        raise ValueError("API-Operation nicht zugelassen.") from None
