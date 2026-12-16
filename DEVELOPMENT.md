# Development log

## 2026-12-16
- Reviewed initial engine, tests, workflow and recent commits. No schedule/manual runs found for prior HEAD.
- Added sec_metadata.py and test_sec_metadata.py: SEC submissions normalization, UTC validation, accession deduplication, item taxonomy, amendment flag and explicit non-eligibility for historical trades until dissemination and prices are established.
- Scheduled workflow now runs unit tests before collection. Metadata module is not yet wired to collector; no live data or trades validated.
- SEC public API: https://www.sec.gov/search-filings/edgar-application-programming-interfaces ; fair access: https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data .
- Next: connect bounded SEC submissions requests, verify actual runner, obtain licensed minute bars and point-in-time security mapping. SEC_USER_AGENT configuration unverified. No paid services or live orders.
- Test execution not yet confirmed at time of this log.
