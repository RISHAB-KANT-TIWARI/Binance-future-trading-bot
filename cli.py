import json
from typing import Optional

import typer

from bot.client import API_KEY, API_SECRET, BinanceClientError
from bot.orders import (
    build_order_payload,
    cancel_order as cancel_order_api,
    place_limit_order,
    place_market_order,
    query_order as query_order_api,
)
from bot.validators import (
    validate_order_type,
    validate_order_id,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

app = typer.Typer(help="Binance Futures Testnet trading bot CLI")


def _has_api_credentials() -> bool:
    return bool(API_KEY and API_SECRET)


def _print_order_result(response: dict) -> None:
    typer.echo("\nOrder result:")
    typer.echo(f"  orderId: {response.get('orderId', 'N/A')}")
    typer.echo(f"  status: {response.get('status', 'N/A')}")
    typer.echo(f"  executedQty: {response.get('executedQty', 'N/A')}")
    typer.echo(f"  avgPrice: {response.get('avgPrice', 'N/A')}")
    typer.echo(f"  symbol: {response.get('symbol', 'N/A')}")


@app.command()
def place_order(
    symbol: str = typer.Option(..., help="Trading symbol, e.g. BTCUSDT"),
    side: str = typer.Option(..., help="Order side: BUY or SELL"),
    order_type: str = typer.Option(..., help="Order type: MARKET or LIMIT"),
    quantity: float = typer.Option(..., help="Order quantity"),
    price: Optional[float] = typer.Option(None, help="Limit price (required for LIMIT orders)"),
    dry_run: bool = typer.Option(False, help="Show order payload without sending")
) -> None:
    try:
        symbol_valid = validate_symbol(symbol)
        side_valid = validate_side(side)
        order_type_valid = validate_order_type(order_type)
        quantity_valid = validate_quantity(quantity)
        price_valid = validate_price(price, order_type_valid)
    except ValueError as exc:
        typer.secho(f"Input error: {exc}", fg=typer.colors.RED)
        raise typer.Exit(code=1)

    payload = build_order_payload(symbol_valid, side_valid, order_type_valid, quantity_valid, price_valid)
    has_api_credentials = _has_api_credentials()

    typer.echo("Order request summary:")
    typer.echo(f"  symbol: {payload['symbol']}")
    typer.echo(f"  side: {payload['side']}")
    typer.echo(f"  type: {payload['type']}")
    typer.echo(f"  quantity: {payload['quantity']}")
    if payload['type'] == 'LIMIT':
        typer.echo(f"  price: {payload['price']}")

    if dry_run or not has_api_credentials:
        if not has_api_credentials:
            typer.secho("API credentials not found. Running in dry-run mode.", fg=typer.colors.YELLOW)
        typer.echo("Dry run payload:")
        typer.echo(json.dumps(payload, indent=2))
        raise typer.Exit(code=0)

    try:
        if order_type_valid == "MARKET":
            response = place_market_order(symbol_valid, side_valid, quantity_valid)
        else:
            response = place_limit_order(symbol_valid, side_valid, quantity_valid, price_valid)

        typer.secho("Order submitted successfully.", fg=typer.colors.GREEN)
        _print_order_result(response)
    except BinanceClientError as exc:
        typer.secho(f"API error: {exc}", fg=typer.colors.RED)
        raise typer.Exit(code=1)


@app.command()
def query_order(
    symbol: str = typer.Option(..., help="Trading symbol, e.g. BTCUSDT"),
    order_id: int = typer.Option(..., help="Order ID to query"),
) -> None:
    try:
        symbol_valid = validate_symbol(symbol)
        order_id_valid = validate_order_id(order_id)
    except ValueError as exc:
        typer.secho(f"Input error: {exc}", fg=typer.colors.RED)
        raise typer.Exit(code=1)

    try:
        response = query_order_api(symbol_valid, order_id_valid)
        typer.secho("Order query successful.", fg=typer.colors.GREEN)
        _print_order_result(response)
        typer.echo(f"  type: {response.get('type', 'N/A')}")
        typer.echo(f"  side: {response.get('side', 'N/A')}")
        typer.echo(f"  origQty: {response.get('origQty', 'N/A')}")
        typer.echo(f"  price: {response.get('price', 'N/A')}")
    except BinanceClientError as exc:
        typer.secho(f"API error: {exc}", fg=typer.colors.RED)
        raise typer.Exit(code=1)


@app.command()
def cancel_order(
    symbol: str = typer.Option(..., help="Trading symbol, e.g. BTCUSDT"),
    order_id: int = typer.Option(..., help="Order ID to cancel"),
) -> None:
    try:
        symbol_valid = validate_symbol(symbol)
        order_id_valid = validate_order_id(order_id)
    except ValueError as exc:
        typer.secho(f"Input error: {exc}", fg=typer.colors.RED)
        raise typer.Exit(code=1)

    try:
        response = cancel_order_api(symbol_valid, order_id_valid)
        typer.secho("Order canceled successfully.", fg=typer.colors.GREEN)
        _print_order_result(response)
        typer.echo(f"  type: {response.get('type', 'N/A')}")
        typer.echo(f"  side: {response.get('side', 'N/A')}")
        typer.echo(f"  origQty: {response.get('origQty', 'N/A')}")
        typer.echo(f"  price: {response.get('price', 'N/A')}")
    except BinanceClientError as exc:
        typer.secho(f"API error: {exc}", fg=typer.colors.RED)
        raise typer.Exit(code=1)


@app.command()
def interactive_order() -> None:
    """Run an interactive order prompt."""
    typer.secho("Interactive Binance Futures Testnet order", fg=typer.colors.CYAN)
    symbol = typer.prompt("Symbol", default="BTCUSDT")
    side = typer.prompt("Side (BUY/SELL)", default="BUY")
    order_type = typer.prompt("Order type (MARKET/LIMIT)", default="MARKET")
    quantity_text = typer.prompt("Quantity", default="0.001")

    try:
        symbol_valid = validate_symbol(symbol)
        side_valid = validate_side(side)
        order_type_valid = validate_order_type(order_type)
        quantity_valid = validate_quantity(float(quantity_text))
    except ValueError as exc:
        typer.secho(f"Input error: {exc}", fg=typer.colors.RED)
        raise typer.Exit(code=1)

    price_valid = None
    if order_type_valid == "LIMIT":
        price_text = typer.prompt("Limit price", default="68000")
        try:
            price_valid = validate_price(float(price_text), order_type_valid)
        except ValueError as exc:
            typer.secho(f"Input error: {exc}", fg=typer.colors.RED)
            raise typer.Exit(code=1)

    dry_run = typer.confirm("Dry run only?", default=True)
    payload = build_order_payload(symbol_valid, side_valid, order_type_valid, quantity_valid, price_valid)
    has_api_credentials = _has_api_credentials()

    typer.echo("Order request summary:")
    typer.echo(f"  symbol: {payload['symbol']}")
    typer.echo(f"  side: {payload['side']}")
    typer.echo(f"  type: {payload['type']}")
    typer.echo(f"  quantity: {payload['quantity']}")
    if payload['type'] == 'LIMIT':
        typer.echo(f"  price: {payload['price']}")

    if dry_run or not has_api_credentials:
        if not has_api_credentials:
            typer.secho("API credentials not found. Running in dry-run mode.", fg=typer.colors.YELLOW)
        typer.echo("Dry run payload:")
        typer.echo(json.dumps(payload, indent=2))
        raise typer.Exit(code=0)

    try:
        if order_type_valid == "MARKET":
            response = place_market_order(symbol_valid, side_valid, quantity_valid)
        else:
            response = place_limit_order(symbol_valid, side_valid, quantity_valid, price_valid)

        typer.secho("Order submitted successfully.", fg=typer.colors.GREEN)
        _print_order_result(response)
    except BinanceClientError as exc:
        typer.secho(f"API error: {exc}", fg=typer.colors.RED)
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
