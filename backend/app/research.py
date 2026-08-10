import os
from datetime import datetime, timezone

import httpx

from .models import ResearchMetric, ResearchSnapshot

# Starter companies already offered by the ATLAS Market Explorer. CIKs are
# stable SEC identifiers, while the market symbol remains the user-facing key.
CIKS = {
    "AAPL": "0000320193",
    "MSFT": "0000789019",
    "NVDA": "0001045810",
    "AMZN": "0001018724",
    "GOOGL": "0001652044",
    "TSLA": "0001318605",
}

METRICS = [
    ("revenue", "Revenue", ("RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues")),
    ("net-income", "Net income", ("NetIncomeLoss",)),
    ("assets", "Total assets", ("Assets",)),
    ("liabilities", "Total liabilities", ("Liabilities",)),
    ("cash", "Cash & equivalents", ("CashAndCashEquivalentsAtCarryingValue",)),
    ("operating-cash-flow", "Operating cash flow", ("NetCashProvidedByUsedInOperatingActivities",)),
]


def _latest_usd_fact(facts: dict, tags: tuple[str, ...]) -> tuple[float | None, str | None, str | None]:
    for tag in tags:
        item = facts.get(tag)
        if not item:
            continue
        values = item.get("units", {}).get("USD", [])
        usable = [
            value
            for value in values
            if value.get("val") is not None and value.get("form") in {"10-K", "10-Q"}
        ]
        if not usable:
            continue
        latest = max(usable, key=lambda value: (value.get("filed", ""), value.get("end", "")))
        return float(latest["val"]), latest.get("end"), latest.get("filed")
    return None, None, None


async def fetch_research_snapshot(symbol: str) -> ResearchSnapshot:
    key = symbol.upper()
    cik = CIKS.get(key)
    now = datetime.now(timezone.utc).isoformat()
    search_url = f"https://www.sec.gov/edgar/search/#/q={key}"
    if not cik:
        return ResearchSnapshot(
            symbol=key,
            company_name=key,
            available=False,
            source_url=search_url,
            fetched_at=now,
            notice="Structured SEC research is currently enabled for the six starter companies. Use EDGAR for other tickers.",
        )

    api_url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
    user_agent = os.getenv(
        "ATLAS_SEC_USER_AGENT",
        "ATLAS-Educational-Stock-Handbook atlas-research@example.com",
    )
    try:
        async with httpx.AsyncClient(timeout=12, follow_redirects=True) as client:
            response = await client.get(
                api_url,
                headers={"User-Agent": user_agent, "Accept-Encoding": "gzip, deflate"},
            )
            response.raise_for_status()
            payload = response.json()
    except (httpx.HTTPError, ValueError):
        return ResearchSnapshot(
            symbol=key,
            company_name=key,
            available=False,
            source_url=api_url,
            fetched_at=now,
            notice="SEC Company Facts could not be reached right now. Open the primary-source link and try ATLAS again later.",
        )

    us_gaap = payload.get("facts", {}).get("us-gaap", {})
    metrics = []
    for metric_key, label, tags in METRICS:
        value, period, filed = _latest_usd_fact(us_gaap, tags)
        metrics.append(
            ResearchMetric(
                key=metric_key,
                label=label,
                value=value,
                period=period,
                filed=filed,
            )
        )
    return ResearchSnapshot(
        symbol=key,
        company_name=payload.get("entityName", key),
        available=any(metric.value is not None for metric in metrics),
        source_url=api_url,
        fetched_at=now,
        metrics=metrics,
        notice="Facts come from company-filed XBRL. Reporting periods can differ; verify the filing before comparing companies.",
    )
