import collections
from typing import Dict, List, Optional

from order import Order, OrderType, Side
from trade import Trade

class MatchingEngine:
    def __init__(self):
        self.order_books: Dict[str, Dict[Side, Dict[float, collections.deque[Order]]]] = {}
        self.orders: Dict[int, Order] = {} # All active orders
        self.trades: List[Trade] = []
        self.next_order_id = 1
        self.next_trade_id = 1

    def place_order(self, user_id: int, symbol: str, order_type: OrderType,
                    side: Side, price: float, quantity: float) -> Optional[Order]:
        
        # Validate order quantity
        if quantity <= 0:
            print(f"Error: Order quantity must be positive. Received {quantity}")
            return None

        # Ensure order book exists for the symbol
        if symbol not in self.order_books:
            self.order_books[symbol] = {Side.BUY: {}, Side.SELL: {}}

        order = Order(self.next_order_id, user_id, symbol, order_type, side, price, quantity)
        self.orders[self.next_order_id] = order
        self.next_order_id += 1

        print(f"Received order: {order}")

        # Process the order
        if order_type == OrderType.MARKET:
            self._process_market_order(order)
        elif order_type == OrderType.LIMIT:
            self._process_limit_order(order)
        
        self._clean_up_filled_orders()
        return order

    def _process_market_order(self, incoming_order: Order):
        if incoming_order.side == Side.BUY:
            self._match_market_buy(incoming_order)
        else:
            self._match_market_sell(incoming_order)

    def _match_market_buy(self, incoming_order: Order):
        # Match market buy against the lowest asks
        sell_side = self.order_books[incoming_order.symbol][Side.SELL]
        
        # Sort asks by price (lowest first) for market buys
        sorted_ask_prices = sorted(sell_side.keys())

        for price in sorted_ask_prices:
            if incoming_order.is_filled:
                break

            orders_at_price = sell_side[price]
            while orders_at_price and not incoming_order.is_filled:
                resting_order = orders_at_price[0] # FIFO
                
                trade_quantity = min(incoming_order.remaining_quantity, resting_order.remaining_quantity)
                if trade_quantity > 0:
                    self._execute_trade(incoming_order, resting_order, price, trade_quantity)

                if resting_order.is_filled:
                    orders_at_price.popleft()
            
            if not orders_at_price:
                del sell_side[price]


    def _match_market_sell(self, incoming_order: Order):
        # Match market sell against the highest bids
        buy_side = self.order_books[incoming_order.symbol][Side.BUY]

        # Sort bids by price (highest first) for market sells
        sorted_bid_prices = sorted(buy_side.keys(), reverse=True)

        for price in sorted_bid_prices:
            if incoming_order.is_filled:
                break

            orders_at_price = buy_side[price]
            while orders_at_price and not incoming_order.is_filled:
                resting_order = orders_at_price[0] # FIFO

                trade_quantity = min(incoming_order.remaining_quantity, resting_order.remaining_quantity)
                if trade_quantity > 0:
                    self._execute_trade(incoming_order, resting_order, price, trade_quantity)

                if resting_order.is_filled:
                    orders_at_price.popleft()

            if not orders_at_price:
                del buy_side[price]


    def _process_limit_order(self, incoming_order: Order):
        if incoming_order.side == Side.BUY:
            self._match_limit_buy(incoming_order)
            if not incoming_order.is_filled:
                self._add_resting_order(incoming_order)
        else: # Side.SELL
            self._match_limit_sell(incoming_order)
            if not incoming_order.is_filled:
                self._add_resting_order(incoming_order)
    
    def _match_limit_buy(self, incoming_order: Order):
        # A limit buy order can match with existing sell orders that are at or below its price
        sell_side = self.order_books[incoming_order.symbol][Side.SELL]
        
        # Consider asks that are less than or equal to the incoming buy order's price
        # Sorted by price (lowest first) for matching
        matching_prices = sorted([p for p in sell_side.keys() if p <= incoming_order.price])

        for price in matching_prices:
            if incoming_order.is_filled:
                break
            
            orders_at_price = sell_side[price]
            while orders_at_price and not incoming_order.is_filled:
                resting_order = orders_at_price[0] # FIFO

                trade_quantity = min(incoming_order.remaining_quantity, resting_order.remaining_quantity)
                if trade_quantity > 0:
                    self._execute_trade(incoming_order, resting_order, price, trade_quantity)

                if resting_order.is_filled:
                    orders_at_price.popleft()
            
            if not orders_at_price:
                del sell_side[price]


    def _match_limit_sell(self, incoming_order: Order):
        # A limit sell order can match with existing buy orders that are at or above its price
        buy_side = self.order_books[incoming_order.symbol][Side.BUY]

        # Consider bids that are greater than or equal to the incoming sell order's price
        # Sorted by price (highest first) for matching
        matching_prices = sorted([p for p in buy_side.keys() if p >= incoming_order.price], reverse=True)

        for price in matching_prices:
            if incoming_order.is_filled:
                break
            
            orders_at_price = buy_side[price]
            while orders_at_price and not incoming_order.is_filled:
                resting_order = orders_at_price[0] # FIFO

                trade_quantity = min(incoming_order.remaining_quantity, resting_order.remaining_quantity)
                if trade_quantity > 0:
                    self._execute_trade(incoming_order, resting_order, price, trade_quantity)

                if resting_order.is_filled:
                    orders_at_price.popleft()
            
            if not orders_at_price:
                del buy_side[price]


    def _add_resting_order(self, order: Order):
        # Add the order to the appropriate side of the order book
        side_book = self.order_books[order.symbol][order.side]
        if order.price not in side_book:
            side_book[order.price] = collections.deque()
        side_book[order.price].append(order)
        print(f"Order {order.order_id} now resting in order book at price {order.price}")

    def _execute_trade(self, incoming_order: Order, resting_order: Order, trade_price: float, trade_quantity: float):
        # Update filled quantities
        incoming_order.filled_quantity += trade_quantity
        resting_order.filled_quantity += trade_quantity

        # Determine buyer and seller
        if incoming_order.side == Side.BUY:
            buyer_id = incoming_order.order_id
            seller_id = resting_order.order_id
        else:
            buyer_id = resting_order.order_id
            seller_id = incoming_order.order_id
        
        trade = Trade(self.next_trade_id, buyer_id, seller_id, trade_price, trade_quantity, incoming_order.symbol)
        self.trades.append(trade)
        self.next_trade_id += 1
        print(f"Executed trade: {trade}")

    def _clean_up_filled_orders(self):
        # Remove fully filled orders from the main orders dictionary
        orders_to_remove = [order_id for order_id, order in self.orders.items() if order.is_filled]
        for order_id in orders_to_remove:
            del self.orders[order_id]

        # Clean up empty price levels in the order books
        for symbol_book in self.order_books.values():
            for side_book in symbol_book.values():
                prices_to_remove = [price for price, orders_deque in side_book.items() if not orders_deque]
                for price in prices_to_remove:
                    del side_book[price]


    def get_order_book(self, symbol: str) -> Dict[Side, Dict[float, List[Order]]]:
        if symbol not in self.order_books:
            return {Side.BUY: {}, Side.SELL: {}}
        
        # Convert deques to lists for easier viewing
        return {
            Side.BUY: {price: list(orders) for price, orders in self.order_books[symbol][Side.BUY].items()},
            Side.SELL: {price: list(orders) for price, orders in self.order_books[symbol][Side.SELL].items()},
        }

    def display_order_book(self, symbol: str):
        book = self.get_order_book(symbol)
        print(f"\n--- Order Book for {symbol} ---")
        
        print("Sell Orders (Asks):")
        # Sort asks from highest price to lowest for display
        ask_prices = sorted(book[Side.SELL].keys(), reverse=True)
        if not ask_prices:
            print("  (Empty)")
        else:
            for price in ask_prices:
                orders_at_price = book[Side.SELL][price]
                total_qty = sum(order.remaining_quantity for order in orders_at_price)
                print(f"  Price: {price:<8.2f} | Total Qty: {total_qty:<8.2f} | Orders: {[f'id{o.order_id}({o.remaining_quantity})' for o in orders_at_price]}")

        print("\nBuy Orders (Bids):")
        # Sort bids from highest price to lowest for display
        bid_prices = sorted(book[Side.BUY].keys(), reverse=True)
        if not bid_prices:
            print("  (Empty)")
        else:
            for price in bid_prices:
                orders_at_price = book[Side.BUY][price]
                total_qty = sum(order.remaining_quantity for order in orders_at_price)
                print(f"  Price: {price:<8.2f} | Total Qty: {total_qty:<8.2f} | Orders: {[f'id{o.order_id}({o.remaining_quantity})' for o in orders_at_price]}")
        print("----------------------------")

    def display_trades(self):
        print("\n--- Executed Trades ---")
        if not self.trades:
            print("  (No trades executed yet)")
        else:
            for trade in self.trades:
                print(f"  {trade}")
        print("-----------------------")
