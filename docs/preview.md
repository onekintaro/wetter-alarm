# Version 0.6.0 preview

::: warning Development only
The stable release remains 0.5.7. The published beta is 0.6.0-beta.1. Changes described as planned below are not a released feature.
:::

## Development features

The development series introduces an asynchronous API client, improved entry isolation and lifecycle handling, an options menu, and opt-in developer tools. See the [published Beta 1 reference](beta-1.md).

## Next beta: simulation design

Planned changes include simulations on the normal entities of a chosen production or test hub, multiple simultaneous warnings with individual validity periods and test flags, append/replace modes, and removal of separate simulation entities. Production dashboards and automations may react to simulated warnings. Keep test equipment isolated and use the test flag where appropriate.

Exact action schemas, supported scenarios and behavior must be verified against the next release before being documented as available. Dedicated flood and forest-fire integration is still planned.

## Shared location data

The documentation already builds from a separate POI snapshot branch. Planned integration behavior:

- Check a small version/checksum manifest once per Home Assistant instance every 24 hours, not once per hub.
- Download only changed data, validate it and keep the last valid persistent cache plus bundled fallback.
- Offer an explicit manual refresh action.
- Avoid a Home Assistant restart for data-only changes.
- Maintain a central, low-frequency POI update job after verifying the upstream endpoint and reuse terms.
- Investigate ETag / Last-Modified support and conditional requests before choosing an upstream polling strategy.

No scheduled Wetter-Alarm requests or dynamic plugin updates are enabled yet.
