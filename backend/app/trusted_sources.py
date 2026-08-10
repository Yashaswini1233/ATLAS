from .models import TrustedSource


TRUSTED_SOURCES = [
    TrustedSource(
        name="U.S. Securities and Exchange Commission",
        domain="sec.gov",
        purpose="Company filings, regulatory disclosures and EDGAR data",
        authority="regulatory",
    ),
    TrustedSource(
        name="Investor.gov",
        domain="investor.gov",
        purpose="Beginner investor education from the U.S. SEC",
        authority="regulatory",
    ),
    TrustedSource(
        name="FINRA",
        domain="finra.org",
        purpose="Investor education, market rules and risk concepts",
        authority="regulatory",
    ),
    TrustedSource(
        name="Company Investor Relations",
        domain="company-specific",
        purpose="Primary earnings releases, presentations and financial reports",
        authority="primary",
    ),
]
