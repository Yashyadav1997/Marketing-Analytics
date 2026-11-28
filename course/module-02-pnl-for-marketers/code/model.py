"""A monthly P&L and cash model for a fictional D2C brand, in plain Python.

The point is to show how a business can be profitable on paper and short of cash at the same time.
Profit is recognised when a sale happens; cash moves when goods are bought, customers or marketplaces
pay, and bills fall due. Growth stretches the gap between the two.

All figures are invented for teaching (Lumen Skin, the fictional brand of Modules 1 and 10). Taxes,
depreciation, interest and financing are left out. Nothing here is financial advice.
"""

from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Params:
    months: int = 18
    orders0: float = 8_000          # orders in month 0 (Module 10: 400,000 sessions x 2%)
    growth: float = 0.0             # monthly growth in orders
    aov: float = 1_150.0
    cogs_pct: float = 0.48          # of gross sales, incl. shipping and payment fees (Module 1: 52% margin)
    return_rate: float = 0.09       # refunded; the goods cannot be resold (Module 1)
    marketplace_share: float = 0.35
    marketplace_commission: float = 0.18   # of gross sales, deducted from the payout
    own_media_pct: float = 0.31     # media as % of own-site gross sales
    marketplace_media_pct: float = 0.04
    fixed_marketing: float = 360_000.0     # agency 180k + creative 140k + tools 40k (Module 10 tree)
    other_fixed: float = 800_000.0         # salaries, rent, admin (invented)
    inventory_lead_months: int = 3  # stock is bought this many months before it is sold
    supplier_pay_months: int = 1    # and paid for this many months after it is bought
    marketplace_payout_days: int = 45
    opening_cash: float = 6_000_000.0
    new_customer_share: float = 0.35       # share of orders that are a customer's first
    media_variable: bool = True     # does media scale with orders (True) or stay at its month-0 level?


@dataclass(frozen=True)
class Month:
    t: int
    orders: float
    gross_sales: float
    refunds: float
    net_revenue: float
    cogs: float
    gross_profit: float             # net revenue - COGS
    commission: float
    media: float
    contribution: float             # gross profit - commission - media (the variable costs)
    fixed: float
    operating_profit: float
    receipts: float
    inventory_paid: float
    cash_flow: float
    closing_cash: float


def orders_at(p: Params, k: int) -> float:
    return p.orders0 * (1 + p.growth) ** k if k >= 0 else p.orders0


def blended_media_pct(p: Params) -> float:
    return (1 - p.marketplace_share) * p.own_media_pct + p.marketplace_share * p.marketplace_media_pct


def delay_split(days: int) -> list[tuple[int, float]]:
    """Month offsets and weights for a payout `days` after the sale, spreading across two months."""
    whole, rem = divmod(days, 30)
    frac = rem / 30
    out = [(whole, 1 - frac)]
    if frac:
        out.append((whole + 1, frac))
    return out


def month_pnl(p: Params, orders: float, base_orders: float | None = None) -> dict:
    """P&L lines for one month at a given order volume. `base_orders` is the volume at which media was
    set, used only when media is treated as fixed."""
    gross = orders * p.aov
    refunds = p.return_rate * gross
    cogs = p.cogs_pct * gross
    commission = p.marketplace_share * p.marketplace_commission * gross
    media_pct = blended_media_pct(p)
    media = media_pct * gross if p.media_variable else media_pct * (base_orders or orders) * p.aov
    gp = gross - refunds - cogs
    contribution = gp - commission - media
    fixed = p.fixed_marketing + p.other_fixed
    return dict(gross_sales=gross, refunds=refunds, net_revenue=gross - refunds, cogs=cogs,
                gross_profit=gp, commission=commission, media=media, contribution=contribution,
                fixed=fixed, operating_profit=contribution - fixed)


def run(p: Params) -> list[Month]:
    """Simulate months 0 .. months-1. Assumptions about the time before month 0: sales were flat at
    orders0, stock purchases for the first months of sales were already made, and any supplier bills
    falling due in the window are paid inside it."""
    L, P = p.inventory_lead_months, p.supplier_pay_months
    splits = delay_split(p.marketplace_payout_days)
    out, cash = [], p.opening_cash
    for t in range(p.months):
        pnl = month_pnl(p, orders_at(p, t), p.orders0)
        # receipts: own-site sales settle in the month; marketplace payouts arrive later and net of commission
        own = (1 - p.marketplace_share) * pnl["gross_sales"] * (1 - p.return_rate)
        market = 0.0
        for offset, w in splits:
            s = t - offset                       # the sales month that pays out now
            g = orders_at(p, s) * p.aov
            market += w * p.marketplace_share * g * (1 - p.return_rate - p.marketplace_commission)
        receipts = own + market
        # inventory bought for the sales of month t - P + L, paid P months after purchase
        inventory_paid = p.cogs_pct * orders_at(p, t - P + L) * p.aov
        cash_flow = receipts - pnl["media"] - pnl["fixed"] - inventory_paid
        cash += cash_flow
        out.append(Month(t=t, orders=orders_at(p, t), receipts=receipts, inventory_paid=inventory_paid,
                         cash_flow=cash_flow, closing_cash=cash, **{k: pnl[k] for k in (
                             "gross_sales", "refunds", "net_revenue", "cogs", "gross_profit", "commission",
                             "media", "contribution", "fixed", "operating_profit")}))
    return out


def funding_gap(months: list[Month]) -> float:
    """Extra cash needed to keep the balance from going below zero (0 if it never does)."""
    return max(0.0, -min(m.closing_cash for m in months))


def bridge(p: Params, months: list[Month]) -> dict:
    """Why cash differs from profit over the whole window: cumulative operating profit, less cash
    tied up in stock bought ahead, less cash tied up in marketplace money not yet paid out."""
    profit = sum(m.operating_profit for m in months)
    inventory_build = sum(m.inventory_paid for m in months) - sum(m.cogs for m in months)
    market_sales_net = sum(p.marketplace_share * m.gross_sales * (1 - p.return_rate - p.marketplace_commission)
                           for m in months)
    market_receipts = sum(m.receipts for m in months) - sum(
        (1 - p.marketplace_share) * m.gross_sales * (1 - p.return_rate) for m in months)
    receivable_build = market_sales_net - market_receipts
    cash_change = months[-1].closing_cash - p.opening_cash
    return dict(operating_profit=profit, inventory_build=inventory_build, receivable_build=receivable_build,
                cash_change=cash_change)


# ---------------------------------------------------------------- operating leverage

def operating_leverage(p: Params, orders: float | None = None) -> float:
    """Degree of operating leverage = (contribution after variable costs) / operating profit.

    If media scales with sales it is a variable cost and already deducted. If it is held fixed, it is a
    fixed cost, so contribution is measured before media."""
    pnl = month_pnl(p, orders if orders is not None else p.orders0, p.orders0)
    contribution = pnl["contribution"] + (0.0 if p.media_variable else pnl["media"])
    return contribution / pnl["operating_profit"]


def numeric_leverage(p: Params, bump: float = 0.01) -> float:
    """% change in operating profit per % change in orders, measured by bumping the volume."""
    base = month_pnl(p, p.orders0, p.orders0)["operating_profit"]
    up = month_pnl(p, p.orders0 * (1 + bump), p.orders0)["operating_profit"]
    return (up / base - 1) / bump


# ---------------------------------------------------------------- channels

def channel_waterfall(p: Params, channel: str) -> dict[str, float]:
    """Contribution per 100 of gross sales, line by line, for 'own_site' or 'marketplace'."""
    if channel not in ("own_site", "marketplace"):
        raise ValueError(channel)
    own = channel == "own_site"
    line = {
        "gross sales": 100.0,
        "less returns": -100 * p.return_rate,
        "less cost of goods": -100 * p.cogs_pct,
        "less marketplace commission": 0.0 if own else -100 * p.marketplace_commission,
        "less media": -100 * (p.own_media_pct if own else p.marketplace_media_pct),
    }
    line["contribution"] = sum(line.values())
    line["days until cash"] = 0.0 if own else float(p.marketplace_payout_days)
    return line


# ---------------------------------------------------------------- link to Module 1

def unit_economics(p: Params) -> dict[str, float]:
    """First-order gross profit per order and loaded CAC implied by this P&L at month 0."""
    first_order_gp = p.aov * (1 - p.return_rate) - p.cogs_pct * p.aov
    pnl = month_pnl(p, p.orders0, p.orders0)
    new_customers = p.new_customer_share * p.orders0
    loaded_cac = (pnl["media"] + p.fixed_marketing) / new_customers
    return dict(first_order_gp=first_order_gp, new_customers=new_customers, loaded_cac=loaded_cac)


def cumulative_gross_profit(p: Params, repeat0: float, decay: float, horizon: int = 24) -> list[float]:
    """Cumulative gross profit per customer by month since first purchase. Month 0 is the first order;
    in month k a customer places a repeat order with probability repeat0 * decay**(k-1)."""
    gp_per_order = p.aov * (1 - p.return_rate) - p.cogs_pct * p.aov
    out, cum = [], gp_per_order
    out.append(cum)
    for k in range(1, horizon):
        cum += repeat0 * decay ** (k - 1) * gp_per_order
        out.append(cum)
    return out


def acquisition_cash_tied_up(p: Params, months_of_growth: int = 1) -> float:
    """Unrecovered acquisition cost per month: new customers x (loaded CAC - first-order gross profit).
    Assumes each new customer's cost is spent up front and only the first order is collected at once."""
    u = unit_economics(p)
    return u["new_customers"] * max(0.0, u["loaded_cac"] - u["first_order_gp"]) * months_of_growth


def break_even_orders(p: Params) -> float:
    """Monthly orders at which operating profit is zero, with media scaling in proportion to sales."""
    base = month_pnl(p, p.orders0, p.orders0)
    per_order = base["contribution"] / p.orders0
    return base["fixed"] / per_order


def cohort_funding_need(p: Params, repeat0: float, decay: float, horizon: int = 24) -> list[float]:
    """Unrecovered acquisition cash by month, summed over every cohort acquired so far.

    A separate lens on the same business, not an addition to the cash model above: each month's new
    customers (a share of that month's orders) cost loaded CAC up front and repay it through gross
    profit as they age. The balance is what has been 'invested in customers' and not yet recovered.
    """
    u = unit_economics(p)
    cum = cumulative_gross_profit(p, repeat0, decay, horizon)
    cac = u["loaded_cac"]
    out = []
    for t in range(p.months):
        total = 0.0
        for c in range(t + 1):
            age = t - c
            n_new = p.new_customer_share * orders_at(p, c)
            total += n_new * max(0.0, cac - cum[min(age, horizon - 1)])
        out.append(total)
    return out


def first_negative_cash_month(months: list[Month]) -> int | None:
    """Index of the first month whose closing cash is below zero, else None."""
    for x in months:
        if x.closing_cash < 0:
            return x.t
    return None
