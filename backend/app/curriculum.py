CURRICULUM = [
    {
        "id": "foundation",
        "title": "Foundations",
        "goal": "Understand companies, shares, markets, trading, prices and risk.",
        "concepts": [
            {"id": "company", "title": "A company", "prerequisites": []},
            {"id": "stock", "title": "A stock", "prerequisites": ["company"]},
            {"id": "market", "title": "The stock market", "prerequisites": ["stock"]},
            {"id": "buy-sell", "title": "Buying & selling", "prerequisites": ["market"]},
            {"id": "price-moves", "title": "Why prices move", "prerequisites": ["buy-sell"]},
            {"id": "risk-basics", "title": "Risk", "prerequisites": ["price-moves"]},
        ],
    },
    {
        "id": "business",
        "title": "Read a Business",
        "goal": "Follow how a public company earns, spends and reports money.",
        "concepts": [
            {"id": "revenue", "title": "Revenue", "prerequisites": ["company"]},
            {"id": "profit", "title": "Profit", "prerequisites": ["revenue"]},
            {"id": "margins", "title": "Margins", "prerequisites": ["profit"]},
            {"id": "balance-sheet", "title": "The balance sheet", "prerequisites": ["profit"]},
            {"id": "cash-flow", "title": "Cash flow", "prerequisites": ["profit"]},
            {"id": "filings", "title": "10-K & 10-Q filings", "prerequisites": ["balance-sheet", "cash-flow"]},
        ],
    },
    {
        "id": "valuation",
        "title": "Value & Markets",
        "goal": "Understand common market and valuation measures without treating them as predictions.",
        "concepts": [
            {"id": "market-cap", "title": "Market cap", "prerequisites": ["stock"]},
            {"id": "eps", "title": "Earnings per share", "prerequisites": ["profit"]},
            {"id": "pe", "title": "P/E ratio", "prerequisites": ["eps"]},
            {"id": "growth-value", "title": "Growth vs value", "prerequisites": ["pe"]},
            {"id": "dividends", "title": "Dividends", "prerequisites": ["stock"]},
            {"id": "volatility", "title": "Volatility", "prerequisites": ["risk-basics"]},
        ],
    },
    {
        "id": "research",
        "title": "Research & Portfolio",
        "goal": "Use evidence to research a business, challenge assumptions and manage concentration risk.",
        "concepts": [
            {"id": "diversification", "title": "Diversification", "prerequisites": ["risk-basics"]},
            {"id": "business-model", "title": "Business model", "prerequisites": ["revenue"]},
            {"id": "competition", "title": "Competition & moat", "prerequisites": ["business-model"]},
            {"id": "management", "title": "Management & governance", "prerequisites": ["filings"]},
            {"id": "risk-checklist", "title": "Risk checklist", "prerequisites": ["diversification", "filings"]},
            {"id": "thesis", "title": "Build a research thesis", "prerequisites": ["risk-checklist", "pe"]},
        ],
    },
]


def flatten_concepts() -> list[dict]:
    return [concept for module in CURRICULUM for concept in module["concepts"]]
