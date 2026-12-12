# Version 0.6.0 preview

::: warning Development only
The stable release remains 0.5.7. The published beta is 0.6.0-beta.1. Changes described as planned below are not a released feature.
:::

## Development features

The development series introduces an asynchronous API client, improved entry isolation and lifecycle handling, an options menu, and opt-in developer tools. See the [published Beta 1 reference](beta-1.md).

## Next beta: simulation design

Planned changes include simulations on the normal entities of a chosen production or test hub, multiple simultaneous warnings with individual validity periods and test flags, append/replace modes, and removal of separate simulation entities. Production dashboards and automations may react to simulated warnings. Keep test equipment isolated and use the test flag where appropriate.

Exact action schemas, supported scenarios and behavior must be verified against the next release before being documented as available. Dedicated flood and forest-fire integration is still planned.

## Live location lookup

The development branch now experiments with live POI ID and coordinate lookup and name / postal-code search. The old bundled database remains in the code but is not the default selection method.

The documentation uses an experimental live control instead of its static directory. API tests returned HTTP 200 for ID and coordinates, but HTTP 401 for text search. Cross-origin browser requests are not yet verified. No authorization bypass or public credentials are included. A supported API access method is required before the text search can be considered functional.

The old data branch is retained. Automatic snapshot refresh is deferred until the new lookup is validated.
