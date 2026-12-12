# Wetter-Alarm documentation

This branch is the independent source for the VitePress documentation website. It contains no Home Assistant integration code.

- [Documentation source](docs/index.md)
- [Plugin development](https://github.com/onekintaro/wetter-alarm/tree/develop/0.6.0)
- [Stable plugin](https://github.com/onekintaro/wetter-alarm/tree/main)
- [Shared POI data](https://github.com/onekintaro/wetter-alarm/tree/data)

## Local build

From a clone of this branch:

```sh
git fetch origin data
git worktree add --detach .data origin/data
npm install
npm run docs:dev
npm run docs:build
```

The build reads the shared POI snapshot from `.data/pois.json`. Set `POI_DATA_FILE` to use a different local file. No Wetter-Alarm API calls are made by the documentation build.

GitHub Pages builds and deploys on pushes to this branch. Allow the `documentation` branch in the `github-pages` environment if deployment protection is enabled.

Plugin releases are independent of documentation deployments.
