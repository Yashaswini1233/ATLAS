from .models import (
    ComparisonMetric,
    CompanyComparison,
    DerivedMetric,
    ResearchIntelligence,
    ResearchQuality,
    ResearchSnapshot,
)


def _values(snapshot: ResearchSnapshot) -> dict[str, float | None]:
    return {metric.key: metric.value for metric in snapshot.metrics}


def _percent(numerator: float | None, denominator: float | None) -> float | None:
    if numerator is None or denominator in (None, 0):
        return None
    return round((numerator / denominator) * 100, 1)


def build_research_intelligence(snapshot: ResearchSnapshot) -> ResearchIntelligence:
    values = _values(snapshot)
    expected = len(snapshot.metrics)
    available = sum(value is not None for value in values.values())
    completeness = round((available / expected) * 100) if expected else 0
    periods = {metric.period for metric in snapshot.metrics if metric.value is not None and metric.period}
    warnings: list[str] = []
    if completeness < 100:
        warnings.append("Some structured SEC facts are missing; verify the original filing.")
    if len(periods) > 1:
        warnings.append("The latest facts use different reporting periods, so compare them with care.")

    return ResearchIntelligence(
        symbol=snapshot.symbol,
        company_name=snapshot.company_name,
        primary_source_url=snapshot.source_url,
        quality=ResearchQuality(
            completeness_percent=completeness,
            status="ready" if completeness == 100 else "partial",
            warnings=warnings,
        ),
        derived_metrics=[
            DerivedMetric(
                key="net-margin",
                label="Net profit margin",
                value=_percent(values.get("net-income"), values.get("revenue")),
                explanation="How much net income remains for every $100 of reported revenue.",
            ),
            DerivedMetric(
                key="liabilities-assets",
                label="Liabilities / assets",
                value=_percent(values.get("liabilities"), values.get("assets")),
                explanation="A simple balance-sheet lens comparing reported obligations with reported assets.",
            ),
            DerivedMetric(
                key="cash-liabilities",
                label="Cash / liabilities",
                value=_percent(values.get("cash"), values.get("liabilities")),
                explanation="A basic liquidity lens; it does not capture every current asset or obligation.",
            ),
            DerivedMetric(
                key="operating-cash-margin",
                label="Operating cash / revenue",
                value=_percent(values.get("operating-cash-flow"), values.get("revenue")),
                explanation="How much operating cash flow is reported relative to revenue.",
            ),
        ],
    )


def compare_snapshots(left: ResearchSnapshot, right: ResearchSnapshot) -> CompanyComparison:
    left_values = _values(left)
    right_values = _values(right)
    labels = {metric.key: metric.label for metric in [*left.metrics, *right.metrics]}
    keys = ("revenue", "net-income", "assets", "liabilities", "cash", "operating-cash-flow")
    return CompanyComparison(
        left_symbol=left.symbol,
        right_symbol=right.symbol,
        metrics=[
            ComparisonMetric(
                key=key,
                label=labels.get(key, key.replace("-", " ").title()),
                left_value=left_values.get(key),
                right_value=right_values.get(key),
            )
            for key in keys
        ],
    )
