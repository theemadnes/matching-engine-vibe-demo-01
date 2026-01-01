class Trade:
    def __init__(self, trade_id: int, buyer_order_id: int, seller_order_id: int,
                 price: float, quantity: float, symbol: str):
        self.trade_id = trade_id
        self.buyer_order_id = buyer_order_id
        self.seller_order_id = seller_order_id
        self.price = price
        self.quantity = quantity
        self.symbol = symbol

    def __repr__(self):
        return (f"Trade(id={self.trade_id}, buyer={self.buyer_order_id}, seller={self.seller_order_id}, "
                f"price={self.price}, quantity={self.quantity}, symbol={self.symbol})")
