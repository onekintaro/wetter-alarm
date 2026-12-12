# API and data

The integration polls the Wetter-Alarm service and converts the responses into Home Assistant entities.

The currently supported implementation uses version 8 of the production API. Newer endpoints and additional warning models are being investigated; they are not automatically supported.

The bundled POI dataset contains location IDs, types, names, cantons and coordinates. It does not contain postal codes. The documentation directory is generated from this local snapshot.

Respect the service provider's terms and avoid unnecessary requests. This is not an official API reference and does not imply permission to use private or test endpoints.
