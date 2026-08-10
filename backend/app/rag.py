import re

from .knowledge import COMPANIES, KNOWLEDGE
from .models import AskResponse, Citation, CompanyResearch
from .vector_retrieval import retrieve_knowledge

TOKEN_PATTERN = re.compile(r"[a-z0-9-]+")

OUT_OF_SCOPE_ANSWER = (
    "That question is outside ATLAS's stock-market learning scope. "
    "Ask me about stocks, companies, markets, trading concepts, financial statements, "
    "valuation, risk, portfolios, or how to research an investment for yourself."
)

FINANCE_SCOPE_PATTERN = re.compile(
    r"\b(stock|stocks|share|shares|market|invest|investing|investment|buy|sell|trading|trade|trader|"
    r"company|business|revenue|sales|profit|income|earnings|expense|margin|cash|cashflow|"
    r"cash flow|debt|equity|asset|liabilit|dividend|yield|return|risk|portfolio|diversif|"
    r"valuation|value|price|market cap|capitalization|pe ratio|p/e|eps|ebitda|balance sheet|"
    r"income statement|financial statement|10-k|10k|10-q|10q|sec|filing|annual report|"
    r"quarter|bull|bear|ipo|etf|index|fund|bond|interest rate|inflation|economy|economic|"
    r"broker|exchange|nasdaq|nyse|s&p|dow|volatility|liquidity|limit order|market order|"
    r"short selling|option|futures|fundamental|technical analysis|chart|graph|ticker|"
    r"make money|makes money|earn money|earns money)\w*\b",
    re.IGNORECASE,
)

PRODUCT_IDENTITY_PATTERN = re.compile(
    r"\b(who are you|what are you|what is (ask )?atlas|what can you do|"
    r"who (created|made|built|developed) (you|atlas)|who is your (creator|developer))\b",
    re.IGNORECASE,
)

PERSONAL_CHAT_PATTERN = re.compile(
    r"\b(are you (single|married)|can i (get|have) your (number|phone|email)|"
    r"your (number|phone|email|address)|date me|go out with me)\b",
    re.IGNORECASE,
)

SOCIAL_PATTERN = re.compile(
    r"^\s*(hi|hello|hey|good (morning|afternoon|evening)|"
    r"how are you|how(?:'s| is) it going|thanks|thank you|thank you very much)[!?.\s]*$",
    re.IGNORECASE,
)


def classify_question(question: str, symbol: str | None = None) -> str:
    """Route deterministic product/safety cases and leave an open semantic fallback."""
    normalized = question.lower()
    if PRODUCT_IDENTITY_PATTERN.search(question):
        return "atlas_identity"
    if SOCIAL_PATTERN.search(question):
        return "social"
    if PERSONAL_CHAT_PATTERN.search(question):
        return "out_of_scope"
    if re.search(r"\b(should i|tell me to|recommend).{0,18}\b(buy|sell|invest)", normalized):
        return "investment_decision"
    if re.search(r"\b(10-k|10k|10-q|10q|sec|filing|annual report|financial statement|revenue|profit|cash flow|margin|eps)\b", normalized):
        return "company_research"
    if symbol:
        return "company_learning"
    if FINANCE_SCOPE_PATTERN.search(question):
        return "market_learning"
    return "general_conversation"


def _tokens(value: str) -> set[str]:
    return set(TOKEN_PATTERN.findall(value.lower()))


def company_research(symbol: str) -> CompanyResearch | None:
    key = symbol.upper()
    profile = COMPANIES.get(key)
    if profile is None:
        return None
    name, overview, earns, watch, url = profile
    return CompanyResearch(
        symbol=key,
        name=name,
        overview=overview,
        earns=earns,
        watch=watch,
        citations=[
            Citation(title=f"{name} Investor Relations", source=name, url=url),
            Citation(title="SEC Company Filings", source="SEC EDGAR", url="https://www.sec.gov/edgar/search/"),
        ],
    )


def answer_question(question: str, symbol: str | None = None) -> AskResponse:
    normalized = question.lower()
    intent = classify_question(question, symbol)
    if PRODUCT_IDENTITY_PATTERN.search(question):
        return AskResponse(
            answer=(
                "I'm Ask ATLAS, the learning assistant inside ATLAS — Your Adaptive Stock Handbook. "
                "I help beginners understand companies, stocks, markets, financial statements, valuation, "
                "risk, and how to research investments using evidence. I don't provide buy or sell recommendations "
                "or personal information about people behind the project."
            ),
            citations=[],
            intent=intent,
        )
    if SOCIAL_PATTERN.search(question):
        if re.search(r"\bhow are you|how(?:'s| is) it going\b", normalized):
            answer = "I'm doing well and ready to help. What would you like to understand about stocks or the market today?"
        elif re.search(r"\bthanks|thank you\b", normalized):
            answer = "You're welcome. Ask me anything about stocks, markets, or company research whenever you're ready."
        else:
            answer = "Hi! What would you like to learn about stocks or markets today?"
        return AskResponse(answer=answer, citations=[], intent=intent)
    if PERSONAL_CHAT_PATTERN.search(question):
        return AskResponse(
            answer=OUT_OF_SCOPE_ANSWER,
            citations=[],
            grounded=False,
            intent=intent,
        )
    if re.search(r"\b(what (ai|model|llm) (powers|are you using)|what powers (you|ask atlas))\b", normalized):
        return AskResponse(
            answer=(
                "Ask ATLAS uses Google Gemini as its language model, combined with ATLAS's "
                "trusted-source retrieval, beginner-learning logic, safety rules, and adaptive learner model."
            ),
            citations=[],
            intent=intent,
        )
    if re.search(r"\b(should i|tell me to|recommend).{0,18}\b(buy|sell|invest)", normalized):
        return AskResponse(
            answer="I can’t recommend buying or selling a stock. I can help you examine what the company does, how it earns money, its financial evidence, and the risks you should research.",
            citations=[],
            grounded=False,
            intent=intent,
        )

    intent_answers = [
        (
            ("revenue increase", "revenue grow", "revenue rise", "profit decrease", "profit fall"),
            "Revenue is the money a company brings in from selling products or services, while profit is what remains after expenses. Revenue can rise while profit falls when costs such as materials, salaries, marketing, interest, taxes, or one-time charges grow faster than sales. That is why investors read both the income statement and cash-flow statement instead of judging a company from revenue alone.",
            4,
        ),
        (
            ("cash flow", "cashflow", "operating cash"),
            "Cash flow tracks actual cash moving into and out of a business. Operating cash flow focuses on cash generated by the core business. It can differ from accounting profit because financial statements include non-cash items and timing differences, so investors often compare both profit and cash flow.",
            4,
        ),
        (
            ("p/e", "pe ratio", "price-to-earnings", "price earnings"),
            "The P/E ratio compares a company's share price with its earnings per share. It tells you how much the market is paying for each dollar of current earnings, but a high or low P/E is not automatically good or bad; growth expectations, business quality, risk, and comparisons with similar companies all matter.",
            4,
        ),
        (
            ("eps", "earnings per share"),
            "Earnings per share, or EPS, expresses a company's profit on a per-share basis. A simplified version is profit available to common shareholders divided by the weighted-average number of shares. EPS is useful for comparison over time, but investors should also examine revenue, cash flow, debt, and whether share count changed.",
            4,
        ),
        (
            ("margin", "profit margin", "gross margin", "operating margin"),
            "A margin shows how much of each dollar of revenue remains after a particular group of costs. Gross margin looks after direct production costs, operating margin includes operating expenses, and net margin reflects the bottom line after all major expenses. Watching margins over time helps reveal whether growth is becoming more or less profitable.",
            4,
        ),
        (
            ("graph", "chart", "line"),
            "A stock chart plots price over time. Each point shows a traded price for that period. An upward section means later prices were higher; a downward section means they were lower. The chart describes the past—it does not predict what happens next.",
            1,
        ),
        (
            ("share price", "stock price", "price mean", "value mean"),
            "The displayed stock price is the latest price at which one share traded. Price alone does not show whether a company is strong or fairly valued; investors also examine revenue, profit, cash flow, debt, growth, and risk.",
            1,
        ),
        (
            ("market cap", "market capitalization"),
            "Market capitalization equals the current share price multiplied by total shares outstanding. It is mainly a measure of company size, not proof that a stock is cheap, expensive, safe, or profitable.",
            2,
        ),
        (
            ("10-k", "10k", "annual report", "financial statement", "filing"),
            "A 10-K is a public company's detailed annual SEC filing. Beginners can start with Business, Risk Factors, Management’s Discussion and Analysis, and the financial statements, then compare the claims with recent 10-Q filings.",
            4,
        ),
        (
            ("risk", "risky", "lose money"),
            "Stock risk means outcomes may differ from what you expect and the price can fall. Research business competition, debt, cash flow, customer concentration, regulation, valuation, and whether one holding would dominate your portfolio.",
            3,
        ),
        (
            ("diversif", "portfolio"),
            "Diversification means spreading exposure across investments instead of depending on one company or idea. It can reduce concentration risk, but it cannot guarantee a profit or prevent every loss.",
            3,
        ),
        (
            ("stock", "share", "ownership"),
            "A stock represents ownership in a company, and a share is one unit of that ownership. The market price can rise or fall as buyers and sellers react to results, expectations, news, and risk.",
            0,
        ),
    ]

    for phrases, explanation, source_index in intent_answers:
        if any(phrase in normalized for phrase in phrases):
            source = KNOWLEDGE[source_index]
            company = company_research(symbol) if symbol else None
            if company:
                explanation += f" For {company.name}, start with its investor-relations reports and SEC filings, then examine: {company.watch.lower()}."
            citations = [Citation(title=source["title"], source=source["source"], url=source["url"])]
            if company:
                citations = company.citations + citations
            return AskResponse(answer=explanation, citations=citations[:3], intent=intent)

    if intent == "general_conversation":
        return AskResponse(
            answer=(
                "Ask ATLAS can continue this conversation when the AI service is available. "
                "For market learning, ask about a company, financial term, chart, risk, valuation, "
                "or how to research evidence for yourself."
            ),
            citations=[],
            grounded=True,
            intent=intent,
        )

    selected = retrieve_knowledge(question + " " + (symbol or ""), top_k=2)
    if not selected:
        selected = [KNOWLEDGE[0], KNOWLEDGE[4]]

    company = company_research(symbol) if symbol else None
    parts = [selected[0]["text"]]
    if company:
        parts.append(f"For {company.name}: {company.overview} It earns money through {company.earns.lower()} Key areas to research include {company.watch.lower()}.")
    elif symbol:
        parts.append(f"ATLAS does not yet have a verified company profile for {symbol.upper()}. Use its official investor-relations page and SEC filings to confirm its business, revenue sources, financial results, and risks before relying on summaries.")
    if len(selected) > 1:
        parts.append(f"Useful next step: {selected[1]['text']}")

    citations = [Citation(title=item["title"], source=item["source"], url=item["url"]) for item in selected]
    if company:
        citations = company.citations + citations
    return AskResponse(answer=" ".join(parts), citations=citations[:4], intent=intent)
