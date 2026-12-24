# Host discovery: login and portal links on institutions' own pages

24 institutions, 24 pages fetched, 8 pages failed, 15 institutions with no candidate (JavaScript-built pages or no login link).

Candidates are leads for review, not hosts: a person checks each before it goes into the registry.

## 1. DTCC (DTC, NSCC, FICC)
- `https://www.dtcc.com/` -> https://www.dtcc.com/ (HTTP 200)

## 2. CME Group (CME Clearing)
- `https://www.cmegroup.com/` -> https://www.cmegroup.com/ (TimeoutError: The read operation timed out)

## 3. Intercontinental Exchange (NYSE, ICE Clear)
- `https://www.ice.com/` -> https://www.ice.com/index (HTTP 200)
  - `sso.ice.com` from "LOGIN" (https://sso.ice.com/memberLogin)
  - `developer.ice.com` from "ICE developer portal" (https://developer.ice.com)

## 4. Nasdaq
- `https://www.nasdaq.com/` -> https://www.nasdaq.com/ (TimeoutError: The read operation timed out)

## 5. Cboe Global Markets
- `https://www.cboe.com/` -> https://www.cboe.com/ (HTTP 200)
  - `www.cboe.com` from "Sign In" (https://www.cboe.com/account/login/)

## 6. OCC (Options Clearing Corporation)
- `https://www.theocc.com/` -> https://www.theocc.com/ (HTTP 403)

## 7. LSEG (London Stock Exchange, LCH)
- `https://www.lseg.com/` -> https://www.lseg.com/en (HTTP 200)
  - `www.lseg.com` from "Product Logins" (https://www.lseg.com/en/product-logins)
  - `clearingservices.lch.com` from "LCH Portal" (https://clearingservices.lch.com/openam/XUI/#login/)
  - `myaccount.lseg.com` from "MyAccount" (https://myaccount.lseg.com/en/signin)
  - `serviceinsight.lseg.com` from "LSEG Service Insight" (https://serviceinsight.lseg.com/signin)
  - `www.lseg.com` from "Sustainability Sustainable growth in a changing world: Seven lessons I’ve learnt" (https://www.lseg.com/en/insights/sustainable-growth-in-a-changing-world-seven-lessons-learnt-from-the-lseg-sustainable-g)

## 8. Euroclear
- `https://www.euroclear.com/` -> https://www.euroclear.com/ (HTTP 403)

## 9. Deutsche Börse Group (Eurex Clearing, Clearstream)
- `https://www.deutsche-boerse.com/` -> https://www.deutsche-boerse.com/dbg-de/ (HTTP 200)
  - `www.deutsche-boerse.com` from "Lieferantenportal" (https://www.deutsche-boerse.com/dbg-de/ueber-uns/kontakt/Lieferantenportal)
  - `karriere.deutsche-boerse.com` from "KARRIERE-PORTAL" (https://karriere.deutsche-boerse.com/)
  - `www.deutsche-boerse.com` from "Weitere Logins" (https://www.deutsche-boerse.com/dbg-de/meta/Weitere-Logins-55326)

## 10. Euronext
- `https://www.euronext.com/` -> https://www.euronext.com/en (HTTP 200)
  - `connect2.euronext.com` from "Connect - client portal" (https://connect2.euronext.com)
  - `www.euronext.com` from "Login" (https://www.euronext.com/en/csd/oslo/login)
  - `www.euronext.com` from "InvestorPortal" (https://www.euronext.com/en/csd/copenhagen/investor-services/investorportal)
  - `www.euronext.com` from "Articles of Association" (https://www.euronext.com/en/csd/copenhagen/corporate-governance/articles-association)
  - `www.euronext.com` from "Investor Portal" (https://www.euronext.com/en/csd/oslo/safekeeping-and-asset-servicing/investor-portal)

## 11. SIX Group
- `https://www.six-group.com/` -> https://www.six-group.com/en/home.html (HTTP 200)
  - `secure.six-swiss-exchange.com` from "To the login page" (https://secure.six-swiss-exchange.com/member_section/login.html)
  - `secure-test.six-swiss-exchange.com` from "Login (Test system)" (https://secure-test.six-swiss-exchange.com/member_section/login.html)
  - `asap.six-group.com` from "To the login page" (https://asap.six-group.com/)
  - `asap-test.six-group.com` from "Login (Test system)" (https://asap-test.six-group.com/)
  - `ibc.six-swiss-exchange.com` from "To the login page" (https://ibc.six-swiss-exchange.com/)
  - `www.exfeed.com` from "To the login page" (https://www.exfeed.com/)
  - `connexor.six-group.com` from "To the login page" (https://connexor.six-group.com/ibe)
  - `connexor-tst.np.six-group.com` from "Login (Test system)" (https://connexor-tst.np.six-group.com/ibe)
  - `ibt.six-group.com` from "To the login page" (https://ibt.six-group.com/issuers/services/connexor/ibt2/login_en.html)
  - `ibt-test.six-group.com` from "Login (Test system)" (https://ibt-test.six-group.com/)
  - `editor.derizone.com` from "To the login page" (https://editor.derizone.com/editor/connexor.html)
  - `editor-test.derizone.com` from "Login (Test system)" (https://editor-test.derizone.com/)
  - `indexdata.six-group.com` from "To the login page" (https://indexdata.six-group.com/login)
  - `disclosure.six-exchange-regulation.com` from "To the login page" (https://disclosure.six-exchange-regulation.com/obligations/management_transaction/ddeal/login_en.html)
  - `disclosure.six-exchange-regulation.com` from "To the login page" (https://disclosure.six-exchange-regulation.com/gui/)
  - `secure.six-swiss-exchange.com` from "To the login page" (https://secure.six-swiss-exchange.com/member_section/reporting/obe-module-web/)
  - `billing.six-group.com` from "To the login page" (https://billing.six-group.com/ebill-bank-portal/ui/)
  - `billing-xp.np.six-group.com` from "Login (test system)" (https://billing-xp.np.six-group.com/ebill-bank-portal/ui/)
  - `billing.six-group.com` from "To the login page" (https://billing.six-group.com/directdebit-bank-portal)
  - `billing.six-group.com` from "To the login page" (https://billing.six-group.com/private/)
  - `billing.six-group.com` from "To the login page" (https://billing.six-group.com/directdebit-customer-portal)
  - `web.banking-services.six-group.com` from "To the login page" (https://web.banking-services.six-group.com/service-management/servicedesk/customer/portal/85)
  - `gate.sic.ch` from "To the login page" (https://gate.sic.ch/cug)
  - `gate.sic.ch` from "Login via internet" (https://gate.sic.ch/chf/sicweb-portal/ui/)
  - `gate-sic.six.ssfn.ch` from "Login via SSFN" (https://gate-sic.six.ssfn.ch/chf/sicweb-portal/ui/)
  - `gate-x-e.np.sic.ch` from "Login via internet" (https://gate-x-e.np.sic.ch/chf/sicweb-portal/ui/)
  - `gate-sic-etu.np.six.ssfn.ch` from "Login via SSFN" (https://gate-sic-etu.np.six.ssfn.ch/chf/sicweb-portal/ui/)
  - `gate-a-e.np.sic.ch` from "Login via internet" (https://gate-a-e.np.sic.ch/chf/sicweb-portal/ui/)
  - `gate-sic-tst.np.six.ssfn.ch` from "Login via SSFN" (https://gate-sic-tst.np.six.ssfn.ch/chf/sicweb-portal/ui/)
  - `gate-x-p.np.sic.ch` from "Login via internet" (https://gate-x-p.np.sic.ch/chf/sicweb-portal/ui/)
  - `gate-sic-int.np.six.ssfn.ch` from "Login via SSFN" (https://gate-sic-int.np.six.ssfn.ch/chf/sicweb-portal/ui/)
  - `gate-a-p.np.sic.ch` from "Login via internet" (https://gate-a-p.np.sic.ch/chf/sicweb-portal/ui/)
  - `gate-sic-ppd.np.six.ssfn.ch` from "Login via SSFN" (https://gate-sic-ppd.np.six.ssfn.ch/chf/sicweb-portal/ui/)
  - `gate.sic.ch` from "Login via internet" (https://gate.sic.ch/eur/sicweb-portal/ui/)
  - `gate-sic.six.ssfn.ch` from "Login via SSFN" (https://gate-sic.six.ssfn.ch/eur/sicweb-portal/ui/)
  - `gate-x-e.np.sic.ch` from "Login via internet" (https://gate-x-e.np.sic.ch/eur/sicweb-portal/ui/)
  - `gate-sic-etu.np.six.ssfn.ch` from "Login via SSFN" (https://gate-sic-etu.np.six.ssfn.ch/eur/sicweb-portal/ui/)
  - `gate-a-e.np.sic.ch` from "Login via internet" (https://gate-a-e.np.sic.ch/eur/sicweb-portal/ui/)
  - `gate-sic-tst.np.six.ssfn.ch` from "Login via SSFN" (https://gate-sic-tst.np.six.ssfn.ch/eur/sicweb-portal/ui/)
  - `gate-x-p.np.sic.ch` from "Login via internet" (https://gate-x-p.np.sic.ch/eur/sicweb-portal/ui/)
  - `gate-sic-int.np.six.ssfn.ch` from "Login via SSFN" (https://gate-sic-int.np.six.ssfn.ch/eur/sicweb-portal/ui/)
  - `gate-a-p.np.sic.ch` from "Login via internet" (https://gate-a-p.np.sic.ch/eur/sicweb-portal/ui/)
  - `gate-sic-ppd.np.six.ssfn.ch` from "Login via SSFN" (https://gate-sic-ppd.np.six.ssfn.ch/eur/sicweb-portal/ui/)
  - `portal.six-group.com` from "To the login page" (https://portal.six-group.com)
  - `sws.six-group.com` from "To the login page" (https://sws.six-group.com/private/en/home.html)
  - `custody.six-group.com` from "To the login page" (https://custody.six-group.com/cockpit/)
  - `custody-etu.np.six-group.com` from "Login (Test system)" (https://custody-etu.np.six-group.com/cockpit/)
  - `sws.six-group.com` from "To the login page" (https://sws.six-group.com)
  - `sws-etu.np.six-group.com` from "Login (Test system)" (https://sws-etu.np.six-group.com)
  - `clearing.six-group.com` from "To the login page" (https://clearing.six-group.com/cockpit)
  - `clearing-etu.np.six-group.com` from "Login (Test system)" (https://clearing-etu.np.six-group.com/cockpit)
  - `clearing.six-group.com` from "To the login page" (https://clearing.six-group.com/member-section/en/home.html)
  - `secure.six-repo.com` from "To the login page" (https://secure.six-repo.com)
  - `collateral-cockpit.six-group.com` from "To the login page" (https://collateral-cockpit.six-group.com)
  - `collateral-cockpit-etu.np.six-group.com` from "Login (Test system)" (https://collateral-cockpit-etu.np.six-group.com)
  - `triparty-agent.six-group.com` from "To the login page" (https://triparty-agent.six-group.com/member-section/en/home.html)
  - `collateralized-products.six-group.com` from "To the login page" (https://collateralized-products.six-group.com/)
  - `collateralized-products-etu.np.six-group.com` from "Login (Test system)" (https://collateralized-products-etu.np.six-group.com/)
  - `career5.successfactors.eu` from "To the login page" (https://career5.successfactors.eu/career?career_company=sixgroupse&amp;lang=en_UK&amp;company=sixgroupse&amp;site=&amp;l)
  - `bip.six-group.com` from "To the login page" (https://bip.six-group.com/)
  - `six.tendertracker.ch` from "To the login page" (https://six.tendertracker.ch)
  - `www.six-group.com` from "SIX Developer Portal" (https://www.six-group.com/en/products-services/specialized-offerings/six-developer-portal.html)
  - `developer.six-group.com` from "SIX Developer Portal" (https://developer.six-group.com/en/home.html)

## 12. Japan Exchange Group (TSE, JSCC)
- `https://www.jpx.co.jp/english/` -> https://www.jpx.co.jp/english/ (HTTP 200)
  - `www.jpx.co.jp` from "JPxData Portal This is a portal site that provides a comprehensive catalog of da" (https://www.jpx.co.jp/english/markets/data-catalog/index.html)
  - `clientportal.jpx.co.jp` from "JPX Client Portal" (https://clientportal.jpx.co.jp/ClientPortalEN/s/)

## 13. JASDEC
- `https://www.jasdec.com/en/` -> https://www.jasdec.com/en/ (HTTP 200)

## 14. HKEX
- `https://www.hkex.com.hk/` -> https://www.hkex.com.hk/?sc_lang=zh-HK (HTTP 200)

## 15. Shanghai Stock Exchange
- `https://english.sse.com.cn/` -> https://english.sse.com.cn/ (HTTP 200)

## 16. Shenzhen Stock Exchange
- `https://www.szse.cn/English/` -> https://www.szse.cn/English/ (URLError: <urlopen error [Errno 104] Connection reset by peer>)

## 17. China Securities Depository and Clearing (CSDC)
- `https://www.chinaclear.cn/` -> https://www.chinaclear.cn/ (HTTP 200)
  - `uums.chinaclear.cn` from "TA参数管理平台" (https://uums.chinaclear.cn/login.action)
  - `custodian.chinaclear.cn` from "资产托管网上服务平台" (https://custodian.chinaclear.cn)
  - `www.chinaclear.cn` from "address" (https://www.chinaclear.cn/zdjs/wzdlck/index_login.shtml)

## 18. National Stock Exchange of India
- `https://www.nseindia.com/` -> https://www.nseindia.com/ (TimeoutError: The read operation timed out)

## 19. BSE
- `https://www.bseindia.com/` -> https://www.bseindia.com/ (HTTP 200)

## 20. Korea Exchange
- `https://global.krx.co.kr/` -> https://global.krx.co.kr/ (HTTP 403)

## 21. Saudi Tadawul Group
- `https://www.saudiexchange.sa/` -> https://www.saudiexchange.sa/ (HTTP 403)

## 22. TMX Group
- `https://www.tmx.com/` -> https://www.tmx.com/ (HTTP 200)

## 23. ASX
- `https://www.asx.com.au/` -> https://www.asx.com.au/ (HTTP 200)
  - `author-p100253-e919674.adobeaemcloud.com` from "address" (https://author-p100253-e919674.adobeaemcloud.com/content/asx/home/about/sustainability.html)

## 24. B3
- `https://www.b3.com.br/en_us/` -> https://www.b3.com.br/en_us/ (HTTP 200)
