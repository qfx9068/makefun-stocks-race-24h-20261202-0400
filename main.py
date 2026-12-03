import os
import sys
from collections import deque

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

# Strategy: diversified dip accumulation.
# For each symbol keep a rolling mean of the last WINDOW closes. Buy a slice
# only when the latest close sits at least DIP below that mean, sizing the
# slice by how deep the dip is (up to SCALE x BASE). Each symbol has its own
# budget so no single name dominates, and positions are held to the end,
# where the replay flattens them: extra round trips only pay the fee,
# slippage and impact twice. Late in the window, pace any unspent budget in
# and, if the filled-trade count is still short of the race minimum, place
# small fallback buys so the guardrail is met by fills, not by hope.
WINDOW = 240
DIP = 0.001
BASE = 30_000_000  # $30 in quote units (USDC, 6 decimals)
SCALE = 3.0
BUDGET = 240_000_000  # $240 per symbol
COOLDOWN = 8
FORCE_FROM = 1000
FORCE_EVERY = 20
FALLBACK_FROM = 1250
FALLBACK_NOTIONAL = 12_000_000  # $12
TARGET_FILLS = 24
MAX_SLIPPAGE_BPS = 300

history = {}
spent = {}
last_buy = {}
fills_seen = 0


def on_batch(state, batch):
    global fills_seen
    for fill in batch.get("fills", []):
        if fill.get("status") == "filled":
            fills_seen += 1
    if state.warming_up:
        # Still record history so the mean is ready when the window opens.
        for symbol in state.symbols:
            close = state.close(symbol)
            if close is not None:
                history.setdefault(symbol, deque(maxlen=WINDOW)).append(close)
        return []

    orders = []
    cash_left = state.cash
    symbols = sorted(state.symbols)
    for symbol in symbols:
        close = state.close(symbol)
        if close is None:
            continue
        hist = history.setdefault(symbol, deque(maxlen=WINDOW))
        hist.append(close)
        if len(hist) < 30:
            continue
        mean = sum(hist) / len(hist)
        used = spent.get(symbol, 0)
        if used >= BUDGET:
            continue
        if state.seq - last_buy.get(symbol, -10**9) < COOLDOWN:
            continue
        below = (mean - close) / mean if mean > 0 else 0.0
        amount = 0
        if below >= DIP:
            amount = int(BASE * min(SCALE, below / DIP))
        elif state.seq >= FORCE_FROM and (state.seq - FORCE_FROM) % FORCE_EVERY == 0:
            # Pace the rest in, but never chase a close far above its mean.
            if close <= mean * 1.001:
                amount = BASE
        if amount <= 0:
            continue
        amount = min(amount, BUDGET - used, cash_left)
        if amount < 1_000_000:
            continue
        # Respect the per-symbol weight cap with room to spare.
        room = state.weight_room(symbol)
        if amount > room:
            amount = room
        if amount < 1_000_000:
            continue
        orders.append({
            "side": "buy",
            "symbol": symbol,
            "notional_quote_units": amount,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        })
        spent[symbol] = used + amount
        last_buy[symbol] = state.seq
        cash_left -= amount

    if state.seq >= FALLBACK_FROM and fills_seen < TARGET_FILLS and len(orders) < 16:
        # One small buy per bar until enough fills have actually landed,
        # walking the symbols in rotation and taking the first that can
        # really take it, so a bar is never wasted on a symbol with no
        # close or no weight room left.
        for step in range(len(symbols)):
            symbol = symbols[(state.seq + step) % len(symbols)]
            if state.close(symbol) is None:
                continue
            amount = min(FALLBACK_NOTIONAL, cash_left, state.weight_room(symbol))
            if amount < 1_000_000:
                continue
            orders.append({
                "side": "buy",
                "symbol": symbol,
                "notional_quote_units": amount,
                "max_slippage_bps": MAX_SLIPPAGE_BPS,
            })
            spent[symbol] = spent.get(symbol, 0) + amount
            break
    return orders


makefun_bars.run(on_batch)
