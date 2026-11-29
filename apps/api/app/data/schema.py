"""Dataset contracts; no industry, currency, or category is encoded in the schema."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

FIELDS = {
    'date': ('Transaction date', ['date', 'transaction_date', 'order_date', 'sales_date', 'timestamp', 'invoice_date', 'day']),
    'product_id': ('Product identifier', ['product_id', 'sku', 'item_id', 'item_code', 'product_code', 'stock_code', 'article']),
    'product_name': ('Product name', ['product_name', 'item_name', 'product', 'item', 'description', 'name']),
    'category': ('Product category', ['category', 'product_category', 'department', 'group', 'family']),
    'quantity': ('Sales quantity', ['quantity', 'qty', 'units_sold', 'sales_quantity', 'units', 'demand', 'count', 'quantity_sold']),
    'unit_price': ('Selling price per unit', ['unit_price', 'selling_price', 'price', 'sales_price', 'retail_price']),
    'revenue': ('Revenue', ['revenue', 'sales', 'sales_amount', 'total', 'amount', 'net_sales', 'line_total', 'total_sales']),
    'unit_cost': ('Cost per unit', ['unit_cost', 'cost_price', 'purchase_price', 'cost_per_unit']),
    'inventory': ('Inventory quantity', ['inventory', 'stock', 'current_inventory', 'stock_on_hand', 'on_hand', 'inventory_quantity']),
    'lead_time': ('Supplier lead time (days)', ['lead_time', 'supplier_lead_time', 'lead_time_days']),
    'customer_id': ('Customer identifier', ['customer_id', 'customer', 'client_id', 'buyer_id']),
    'region': ('Geographic region', ['region', 'location', 'country', 'territory', 'city']),
    'discount': ('Discount (source units)', ['discount', 'discount_amount', 'discount_percent']),
    'promotion': ('Promotion indicator', ['promotion', 'promo', 'on_promotion', 'onpromotion', 'promotion_indicator', 'is_promotion']),
}
NUMERIC = {'quantity', 'unit_price', 'revenue', 'unit_cost', 'inventory', 'lead_time', 'discount'}
MEASURES = {'quantity', 'revenue', 'inventory'}

class ProcessOptions(BaseModel):
    model_config = ConfigDict(extra='forbid')
    mapping: dict[str, str] = Field(max_length=30)
    sheet: str | None = Field(default=None, max_length=200)
    currency: str = Field(default='INR', pattern=r'^[A-Z]{3}$')
    unit: str = Field(default='units', min_length=1, max_length=40)
    date_format: Literal['auto', 'iso', 'day_first', 'month_first', 'excel'] = 'auto'
    number_format: Literal['decimal_dot', 'decimal_comma'] = 'decimal_dot'
    remove_duplicates: bool = False
    quarantine_invalid: bool = True
    derive_revenue: bool = True
