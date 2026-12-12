# API and data

The integration polls the Wetter-Alarm service and converts the responses into Home Assistant entities.

The currently supported implementation uses version 8 of the production API. Newer endpoints and additional warning models are being investigated; they are not automatically supported.

The bundled POI dataset contains location IDs, types, names, cantons and coordinates. It does not contain postal codes. The documentation now exposes an experimental live lookup control. Version 9 POI detail and coordinate responses include postal codes where available. Text search returned HTTP 401 in tests; browser CORS is unverified. The legacy snapshot and directory are retained but inactive. Automatic snapshot refresh is deferred.

Respect the service provider's terms and avoid unnecessary requests. This is not an official API reference and does not imply permission to use private or test endpoints.
