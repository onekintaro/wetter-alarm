# POI lookup development notes

12 December 2026: supplied HTTP fixtures show HTTP 401 for native name, postal-code and suggestions requests; version 9 POI detail and coordinate resolution returned HTTP 200. No public third-party authorization procedure has been confirmed. Do not use app credentials or automatically register devices without a supported access method.

The default development text search now uses the documented [GeoAdmin SearchServer](https://docs.geo.admin.ch/access-data/search.html) for Swiss geographic results. The user selects one result, then the integration calls the Wetter-Alarm coordinate endpoint and displays the actual POI for confirmation. This is nearest-location selection, not an exact native POI search. GeoAdmin IDs never become Wetter-Alarm IDs. No bulk lookups, no background geocoding, no addresses in search origins.

The native search and legacy snapshot remain in the repository but are disabled by default. Map and direct POI ID lookup remain available. International text search is not implemented by this provider. Existing config entries, weather polling and alert logic are unchanged.

Sources: [GeoAdmin terms](https://www.geo.admin.ch/de/allgemeine-nutzungsbedingungen-bgdi/), [Wetter-Alarm legal information](https://wetteralarm.ch/rechtliches.html), [Wetter-Alarm contact](https://wetteralarm.ch/kontakt.html). Confirm supported third-party access, rate limits and permitted use with the provider before publishing a native authentication implementation.
