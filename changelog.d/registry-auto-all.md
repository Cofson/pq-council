### Changed
- The daily CoinGecko refresh now commits and publishes every refresh on its own, not only ranks-only ones. New assets are published as "Not yet classified" and the workflow opens an issue listing them; publishing does not wait for the classification. If the tests fail on a refresh, nothing is published and it goes to a branch instead.
