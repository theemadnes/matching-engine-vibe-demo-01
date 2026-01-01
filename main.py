from order import Order, OrderType, Side
from matching_engine import MatchingEngine

def main():
    engine = MatchingEngine()
    symbol = "BTC/USD"

    print("--- Initializing Matching Engine Demo ---")

    # --- Place some initial limit orders to form a book ---
    print("\n--- Placing initial limit orders ---")
    engine.place_order(user_id=101, symbol=symbol, order_type=OrderType.LIMIT, side=Side.BUY, price=60000.00, quantity=0.5)
    engine.place_order(user_id=102, symbol=symbol, order_type=OrderType.LIMIT, side=Side.BUY, price=59999.00, quantity=2.1)
    engine.place_order(user_id=103, symbol=symbol, order_type=OrderType.LIMIT, side=Side.BUY, price=59995.00, quantity=5.0)
    engine.place_order(user_id=104, symbol=symbol, order_type=OrderType.LIMIT, side=Side.SELL, price=60001.00, quantity=1.2)
    engine.place_order(user_id=105, symbol=symbol, order_type=OrderType.LIMIT, side=Side.SELL, price=60002.00, quantity=0.8)
    engine.place_order(user_id=106, symbol=symbol, order_type=OrderType.LIMIT, side=Side.SELL, price=60005.00, quantity=3.4)

    engine.display_order_book(symbol)
    engine.display_trades()

    # --- Test Market Buy Order ---
    print("\n--- Test Case 1: Market Buy Order (partially fills, then fills more) ---")
    market_buy_order = engine.place_order(user_id=201, symbol=symbol, order_type=OrderType.MARKET, side=Side.BUY, price=0.0, quantity=2.0)
    engine.display_order_book(symbol)
    engine.display_trades()

    # --- Test Market Sell Order ---
    print("\n--- Test Case 2: Market Sell Order ---")
    market_sell_order = engine.place_order(user_id=202, symbol=symbol, order_type=OrderType.MARKET, side=Side.SELL, price=0.0, quantity=0.3)
    engine.display_order_book(symbol)
    engine.display_trades()

    # --- Test Limit Buy Order (resting) ---
    print("\n--- Test Case 3: Limit Buy Order (rests in book) ---")
    limit_buy_resting = engine.place_order(user_id=203, symbol=symbol, order_type=OrderType.LIMIT, side=Side.BUY, price=59998.00, quantity=1.0)
    engine.display_order_book(symbol)
    engine.display_trades()

    # --- Test Limit Sell Order (rests in book) ---
    print("\n--- Test Case 4: Limit Sell Order (rests in book) ---")
    limit_sell_resting = engine.place_order(user_id=204, symbol=symbol, order_type=OrderType.LIMIT, side=Side.SELL, price=60003.00, quantity=0.7)
    engine.display_order_book(symbol)
    engine.display_trades()

    # --- Test Limit Buy Order (immediately fills some) ---
    print("\n--- Test Case 5: Limit Buy Order (fills against existing asks) ---")
    limit_buy_fill = engine.place_order(user_id=205, symbol=symbol, order_type=OrderType.LIMIT, side=Side.BUY, price=60003.00, quantity=1.0)
    engine.display_order_book(symbol)
    engine.display_trades()

    # --- Test Limit Sell Order (immediately fills some) ---
    print("\n--- Test Case 6: Limit Sell Order (fills against existing bids) ---")
    limit_sell_fill = engine.place_order(user_id=206, symbol=symbol, order_type=OrderType.LIMIT, side=Side.SELL, price=59999.00, quantity=2.0)
    engine.display_order_book(symbol)
    engine.display_trades()
    
    # --- Test an order that fully crosses the spread and rests ---
    print("\n--- Test Case 7: Aggressive Limit Buy (crosses spread and rests) ---")
    aggressive_limit_buy = engine.place_order(user_id=207, symbol=symbol, order_type=OrderType.LIMIT, side=Side.BUY, price=60004.00, quantity=3.0)
    engine.display_order_book(symbol)
    engine.display_trades()

if __name__ == "__main__":
    main()
