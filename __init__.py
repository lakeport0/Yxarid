"""
Klaviaturalar paketi
"""
from .main_menu import get_main_menu
from .products import (
    get_products_menu, 
    get_product_actions_keyboard,
    get_products_pagination_keyboard,
    get_product_edit_keyboard
)
from .firms import (
    get_firms_menu, 
    get_firm_actions_keyboard,
    get_firms_list_keyboard
)
from .categories import (
    get_categories_menu,
    get_categories_list_keyboard
)
from .purchase import (
    get_purchase_main_menu,
    get_purchase_method_keyboard,
    get_firms_keyboard,
    get_categories_keyboard,
    get_products_keyboard,
    get_quantity_keyboard,
    get_purchase_list_keyboard,
    get_purchase_item_actions,
    get_confirm_keyboard,
    get_purchase_history_keyboard
)
from .common import (
    get_back_keyboard,
    get_confirm_keyboard as get_common_confirm_keyboard,
    get_cancel_keyboard,
    get_skip_keyboard
)

__all__ = [
    # Main menu
    'get_main_menu',
    
    # Products
    'get_products_menu',
    'get_product_actions_keyboard',
    'get_products_pagination_keyboard',
    'get_product_edit_keyboard',
    
    # Firms
    'get_firms_menu',
    'get_firm_actions_keyboard',
    'get_firms_list_keyboard',
    
    # Categories
    'get_categories_menu',
    'get_categories_list_keyboard',
    
    # Purchase
    'get_purchase_main_menu',
    'get_purchase_method_keyboard',
    'get_firms_keyboard',
    'get_categories_keyboard',
    'get_products_keyboard',
    'get_quantity_keyboard',
    'get_purchase_list_keyboard',
    'get_purchase_item_actions',
    'get_confirm_keyboard',
    'get_purchase_history_keyboard',
    
    # Common
    'get_back_keyboard',
    'get_common_confirm_keyboard',
    'get_cancel_keyboard',
    'get_skip_keyboard',
]