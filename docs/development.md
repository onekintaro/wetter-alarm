# Development

::: warning Preview features
Developer mode, test hubs, simulation actions and API diagnostics belong to the 0.6.0 development series. Their behavior is evolving. They are not part of stable 0.5.7.
:::

## Development builds

Use the [development branch](https://github.com/onekintaro/wetter-alarm/tree/develop/0.6.0) for source review. Install published pre-releases only on an appropriate test system.

Developer mode is off by default. Test hubs are opt-in and have separate configuration entries. Local mock data can be used without contacting an external API. Remote test environments have not been verified and must only be used with permission.

Simulation behavior is being revised for the next beta. Check the installed version's action descriptions and release notes rather than relying on future action schemas.

For the published beta's action names, options and test-hub setup, see the [Beta 1 developer reference](beta-1.md).

## Contribute

Read the [contribution guidelines](https://github.com/onekintaro/wetter-alarm/blob/main/CONTRIBUTING.md). Keep changes readable and focused, include tests, and do not reformat unrelated code.

## Documentation development

Clone the independent `documentation` branch and use Node.js:

```sh
git fetch origin data
git worktree add --detach .data origin/data
npm install
npm run docs:dev
npm run docs:build
```

The build generates regional search files from the shared `data` branch snapshot. Generated files are not committed. It does not call the Wetter-Alarm API.

The Pages workflow runs on pushes to the documentation branch. Pages must use GitHub Actions and the github-pages environment must permit this branch.
