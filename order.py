from enum import Enum, auto

class OrderType(Enum):
    LIMIT = auto()
    MARKET = auto()

class Side(Enum):
    BUY = auto()
    SELL = auto()

class Order:
    def __init__(self, order_id: int, user_id: int, symbol: str,
                 order_type: OrderType, side: Side, price: float, quantity: float):
        self.order_id = order_id
        self.user_id = user_id
        self.symbol = symbol
        self.order_type = order_type
        self.side = side
        self.price = price
        self.quantity = quantity
        self.filled_quantity = 0.0

    @property
    def remaining_quantity(self) -> float:
        return self.quantity - self.filled_quantity

    @property
    def is_filled(self) -> bool:
        return self.remaining_quantity <= 0

    def __repr__(self):
        return (f"Order(id={self.order_id}, user={self.user_id}, symbol={self.symbol}, "
                f"type={self.order_type.name}, side={self.side.name}, price={self.price}, "
                f"qty={self.quantity}, filled={self.filled_quantity})")

