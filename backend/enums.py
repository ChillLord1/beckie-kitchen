import enum
 
class UserRole(enum.StrEnum):
    ADMIN = "admin"
    CUSTOMER = "customer"
 
 
class OrderStatus(enum.StrEnum):
    PENDING = "Pending"
    PROCESSING = "Processing"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"
 
class MenuCategory(enum.StrEnum):
    RICE = "Rice"
    Swallow = "Swallow"
    Soup = "Soup"
    Snacks = "Snacks"
    Drinks = "Drinks"