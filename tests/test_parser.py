from src.parser import (
    build_efts_query,
    build_sec_filing_url,
    build_xml_urls,
    extract_filename,
    filter_unseen,
    matches_filters,
    parse_form_4_xml,
    tx_dedup_key,
)

SAMPLE_FORM4_XML = """<?xml version="1.0"?>
<ownershipDocument>
  <schemaVersion>X0609</schemaVersion>
  <documentType>4</documentType>
  <periodOfReport>2026-12-10</periodOfReport>
  <issuer>
    <issuerCik>0001045810</issuerCik>
    <issuerName>NVIDIA CORP</issuerName>
    <issuerTradingSymbol>NVDA</issuerTradingSymbol>
  </issuer>
  <reportingOwner>
    <reportingOwnerId>
      <rptOwnerCik>0001197649</rptOwnerCik>
      <rptOwnerName>Huang Jen Hsun</rptOwnerName>
    </reportingOwnerId>
    <reportingOwnerRelationship>
      <isDirector>1</isDirector>
      <isOfficer>1</isOfficer>
      <isTenPercentOwner>0</isTenPercentOwner>
      <officerTitle>President and CEO</officerTitle>
    </reportingOwnerRelationship>
  </reportingOwner>
  <aff10b5One>1</aff10b5One>
  <nonDerivativeTable>
    <nonDerivativeTransaction>
      <securityTitle><value>Common Stock</value></securityTitle>
      <transactionDate><value>2026-12-09</value></transactionDate>
      <transactionCoding>
        <transactionFormType>4</transactionFormType>
        <transactionCode>S</transactionCode>
      </transactionCoding>
      <transactionAmounts>
        <transactionShares><value>15000</value></transactionShares>
        <transactionPricePerShare><value>140.50</value></transactionPricePerShare>
        <transactionAcquiredDisposedCode><value>D</value></transactionAcquiredDisposedCode>
      </transactionAmounts>
      <postTransactionAmounts>
        <sharesOwnedFollowingTransaction><value>75000000</value></sharesOwnedFollowingTransaction>
      </postTransactionAmounts>
      <ownershipNature>
        <directOrIndirectOwnership><value>D</value></directOrIndirectOwnership>
      </ownershipNature>
    </nonDerivativeTransaction>
    <nonDerivativeTransaction>
      <securityTitle><value>Common Stock</value></securityTitle>
      <transactionDate><value>2026-12-10</value></transactionDate>
      <transactionCoding>
        <transactionFormType>4</transactionFormType>
        <transactionCode>P</transactionCode>
      </transactionCoding>
      <transactionAmounts>
        <transactionShares><value>100</value></transactionShares>
        <transactionPricePerShare><value>50.00</value></transactionPricePerShare>
        <transactionAcquiredDisposedCode><value>A</value></transactionAcquiredDisposedCode>
      </transactionAmounts>
      <postTransactionAmounts>
        <sharesOwnedFollowingTransaction><value>75000100</value></sharesOwnedFollowingTransaction>
      </postTransactionAmounts>
      <ownershipNature>
        <directOrIndirectOwnership><value>I</value></directOrIndirectOwnership>
      </ownershipNature>
    </nonDerivativeTransaction>
  </nonDerivativeTable>
</ownershipDocument>
"""

SAMPLE_DIRECTOR_FOOTNOTE_XML = """<?xml version="1.0"?>
<ownershipDocument>
  <documentType>4</documentType>
  <periodOfReport>2026-12-08</periodOfReport>
  <issuer>
    <issuerCik>0000789019</issuerCik>
    <issuerName>MICROSOFT CORP</issuerName>
    <issuerTradingSymbol>MSFT</issuerTradingSymbol>
  </issuer>
  <reportingOwner>
    <reportingOwnerId>
      <rptOwnerCik>0001195358</rptOwnerCik>
      <rptOwnerName>Scharf Charles W</rptOwnerName>
    </reportingOwnerId>
    <reportingOwnerRelationship>
      <isDirector>true</isDirector>
      <isOfficer>false</isOfficer>
      <isTenPercentOwner>false</isTenPercentOwner>
    </reportingOwnerRelationship>
  </reportingOwner>
  <aff10b5One>0</aff10b5One>
  <nonDerivativeTable>
    <nonDerivativeTransaction>
      <transactionDate><value>2026-12-08</value></transactionDate>
      <transactionCoding><transactionCode>P</transactionCode></transactionCoding>
      <transactionAmounts>
        <transactionShares><value>500</value></transactionShares>
        <transactionPricePerShare><value>430.00</value></transactionPricePerShare>
        <transactionAcquiredDisposedCode><value>A</value></transactionAcquiredDisposedCode>
      </transactionAmounts>
      <postTransactionAmounts>
        <sharesOwnedFollowingTransaction><value>12500</value></sharesOwnedFollowingTransaction>
      </postTransactionAmounts>
      <ownershipNature>
        <directOrIndirectOwnership><value>D</value></directOrIndirectOwnership>
      </ownershipNature>
    </nonDerivativeTransaction>
  </nonDerivativeTable>
  <footnotes>
    <footnote id="F1">Effected pursuant to a Rule 10b5-1 trading plan adopted on May 1, 2026.</footnote>
  </footnotes>
</ownershipDocument>
"""

SAMPLE_NEGATED_10B51_XML = """<?xml version="1.0"?>
<ownershipDocument>
  <documentType>4</documentType>
  <issuer>
    <issuerCik>0000320193</issuerCik>
    <issuerName>Apple Inc.</issuerName>
    <issuerTradingSymbol>AAPL</issuerTradingSymbol>
  </issuer>
  <reportingOwner>
    <reportingOwnerId>
      <rptOwnerCik>0001214156</rptOwnerCik>
      <rptOwnerName>Cook Timothy D</rptOwnerName>
    </reportingOwnerId>
    <reportingOwnerRelationship>
      <isDirector>1</isDirector>
      <isOfficer>1</isOfficer>
      <isTenPercentOwner>0</isTenPercentOwner>
      <officerTitle>Chief Executive Officer</officerTitle>
    </reportingOwnerRelationship>
  </reportingOwner>
  <aff10b5One>false</aff10b5One>
  <nonDerivativeTable>
    <nonDerivativeTransaction>
      <transactionDate><value>2026-12-05</value></transactionDate>
      <transactionCoding><transactionCode>P</transactionCode></transactionCoding>
      <transactionAmounts>
        <transactionShares><value>1000</value></transactionShares>
        <transactionPricePerShare><value>250.00</value></transactionPricePerShare>
        <transactionAcquiredDisposedCode><value>A</value></transactionAcquiredDisposedCode>
      </transactionAmounts>
      <postTransactionAmounts>
        <sharesOwnedFollowingTransaction><value>3281000</value></sharesOwnedFollowingTransaction>
      </postTransactionAmounts>
      <ownershipNature>
        <directOrIndirectOwnership><value>D</value></directOrIndirectOwnership>
      </ownershipNature>
    </nonDerivativeTransaction>
  </nonDerivativeTable>
  <footnotes>
    <footnote id="F1">This transaction was not made pursuant to a Rule 10b5-1 trading plan.</footnote>
  </footnotes>
</ownershipDocument>
"""


def test_url_builders_and_efts_query():
    fn = extract_filename("0002152188-26-000012:wk-form4_1797026626.xml")
    assert fn == "wk-form4_1797026626.xml"
    urls = build_xml_urls(["0002152188", "0001045810", "0002152188"], "0002152188-26-000012", fn)
    assert urls == [
        ("2152188", "https://www.sec.gov/Archives/edgar/data/2152188/000215218826000012/wk-form4_1797026626.xml"),
        ("1045810", "https://www.sec.gov/Archives/edgar/data/1045810/000215218826000012/wk-form4_1797026626.xml"),
    ]
    assert build_sec_filing_url("2152188", "0002152188-26-000012", fn, xsl="xslF345X06") == (
        "https://www.sec.gov/Archives/edgar/data/2152188/000215218826000012/xslF345X06/wk-form4_1797026626.xml"
    )
    assert build_efts_query(["NVDA", "MSFT"], "") == '"NVDA" OR "MSFT"'
    assert build_efts_query(["NVDA"], "Huang") == '("NVDA") Huang'


def test_parse_form_4_xml_and_10b51_detection():
    rows = parse_form_4_xml(
        SAMPLE_FORM4_XML,
        accession_number="0001197649-26-000001",
        filing_date="2026-12-11",
        xml_url="https://www.sec.gov/Archives/edgar/data/1197649/000119764926000001/form4.xml",
        sec_filing_url="https://www.sec.gov/Archives/edgar/data/1197649/000119764926000001/xslF345X06/form4.xml",
    )
    assert len(rows) == 2
    sale, buy = rows
    assert sale["ticker"] == "NVDA"
    assert sale["issuerName"] == "NVIDIA CORP"
    assert sale["issuerCik"] == "0001045810"
    assert sale["insiderName"] == "Huang Jen Hsun"
    assert sale["insiderTitle"] == "President and CEO"
    assert sale["isOfficer"] is True
    assert sale["isDirector"] is True
    assert sale["isTenPercentOwner"] is False
    assert sale["transactionCode"] == "S"
    assert sale["transactionLabel"] == "Open-Market Sale"
    assert sale["acquiredDisposed"] == "D"
    assert sale["shares"] == 15000.0
    assert sale["pricePerShareUsd"] == 140.5
    assert sale["totalValueUsd"] == 2107500.0
    assert sale["sharesOwnedAfter"] == 75000000.0
    assert sale["directOrIndirect"] == "D"
    assert sale["is10b51Plan"] is True
    assert buy["transactionCode"] == "P"
    assert buy["totalValueUsd"] == 5000.0

    # Footnote positive 10b5-1 detection + non-officer Director fallback title
    dir_rows = parse_form_4_xml(SAMPLE_DIRECTOR_FOOTNOTE_XML, accession_number="0001195358-26-000001")
    assert len(dir_rows) == 1
    assert dir_rows[0]["isOfficer"] is False
    assert dir_rows[0]["isDirector"] is True
    assert dir_rows[0]["insiderTitle"] == "Director"
    assert dir_rows[0]["is10b51Plan"] is True

    # Negated 10b5-1 footnote should remain False
    neg_rows = parse_form_4_xml(SAMPLE_NEGATED_10B51_XML, accession_number="0001214156-26-000001")
    assert neg_rows[0]["is10b51Plan"] is False


def test_matches_filters():
    sale, tiny_buy = parse_form_4_xml(SAMPLE_FORM4_XML, accession_number="0001197649-26-000001")
    dir_buy = parse_form_4_xml(SAMPLE_DIRECTOR_FOOTNOTE_XML, accession_number="0001195358-26-000001")[0]

    assert matches_filters(sale, tickers={"NVDA"}, transaction_codes={"P", "S"}, officers_only=True, min_total_value_usd=10000)
    assert not matches_filters(tiny_buy, tickers={"NVDA"}, transaction_codes={"P", "S"}, officers_only=True, min_total_value_usd=10000)
    assert not matches_filters(sale, tickers={"NVDA"}, transaction_codes={"P"}, officers_only=True, min_total_value_usd=0)
    assert not matches_filters(dir_buy, tickers={"MSFT"}, transaction_codes={"P"}, officers_only=True, min_total_value_usd=10000)
    assert matches_filters(dir_buy, tickers={"MSFT"}, transaction_codes={"P"}, officers_only=False, min_total_value_usd=10000)
    assert not matches_filters(dir_buy, tickers={"NVDA"}, transaction_codes=set(), officers_only=False, min_total_value_usd=0)


def test_only_new_dedup():
    rows = parse_form_4_xml(SAMPLE_FORM4_XML, accession_number="0001197649-26-000001")
    indexed = [(tx_dedup_key("0001197649-26-000001", i), r) for i, r in enumerate(rows)]
    seen = {"0001197649-26-000001:0"}

    # only_new=True drops already-seen tx 0 and keeps fresh tx 1
    fresh = filter_unseen(indexed, seen, only_new=True)
    assert [k for k, _ in fresh] == ["0001197649-26-000001:1"]

    # only_new=False keeps both rows while still preventing duplicate keys inside one batch
    dup_batch = indexed + [indexed[0]]
    all_rows = filter_unseen(dup_batch, seen, only_new=False)
    assert [k for k, _ in all_rows] == ["0001197649-26-000001:0", "0001197649-26-000001:1"]
