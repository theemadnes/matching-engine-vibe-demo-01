# Matching Engine Vibe Demo 01

This project implements a simplified matching engine for a stock/crypto exchange, demonstrating core concepts like order books, different order types, and the matching process.

## Project Structure

-   `order.py`: Defines the `Order` class, `OrderType` (LIMIT, MARKET), and `Side` (BUY, SELL) enums.
-   `trade.py`: Defines the `Trade` class, representing an executed transaction.
-   `matching_engine.py`: Contains the `MatchingEngine` class, which manages the order book, processes orders, and executes trades based on price-time priority.
-   `main.py`: A demonstration script that initializes the matching engine, places various types of orders (limit, market, aggressive limit), and displays the state of the order book and executed trades.

## How to Run

1.  **Navigate to the project directory:**
    ```bash
    cd matching-engine-vibe-demo-01
    ```

2.  **Run the main demonstration script:**
    ```bash
    python main.py
    ```

## Demonstration Overview

The `main.py` script will:

1.  **Initialize an empty order book** for the `BTC/USD` symbol.
2.  **Place a set of initial limit buy and sell orders** to populate the order book.
3.  **Display the initial order book** and confirm no trades have occurred yet.
4.  **Demonstrate various order types:**
    *   **Market Buy:** Shows how a market order consumes available sell orders from the ask side.
    *   **Market Sell:** Shows how a market order consumes available buy orders from the bid side.
    *   **Limit Order (resting):** Places a limit order that does not immediately match and rests in the order book.
    *   **Limit Order (partial fill):** Places a limit order that partially matches existing orders and then rests for the remaining quantity.
    *   **Aggressive Limit Order:** Places a limit order that crosses the current spread, potentially filling against multiple opposite orders, and then rests in the book for any remaining quantity.
5.  **After each significant step, it will display:**
    *   The current state of the order book for `BTC/USD`.
    *   A list of all trades executed up to that point.

Observe the console output to see how orders are processed, how the quantities in the order book change, and when trades are executed.
