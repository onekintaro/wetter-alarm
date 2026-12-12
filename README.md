# Wetter-Alarm documentation

This branch is the independent source for the VitePress documentation website. It contains no Home Assistant integration code.

- [Documentation source](docs/index.md)
- [Plugin development](https://github.com/onekintaro/wetter-alarm/tree/develop/0.6.0)
- [Stable plugin](https://github.com/onekintaro/wetter-alarm/tree/main)
- [Shared POI data](https://github.com/onekintaro/wetter-alarm/tree/data)

## Local build

From a clone of this branch:

```sh
npm install
npm run docs:dev
npm run docs:build
```

The live POI preview requests data only at runtime. The build no longer depends on the data branch. The legacy component and preparation script are retained; to prepare the legacy snapshot manually, check out data into .data and run npm run docs:prepare. No Wetter-Alarm API calls are made by the documentation build.

GitHub Pages builds and deploys on pushes to this branch. Allow the `documentation` branch in the `github-pages` environment if deployment protection is enabled.

Plugin releases are independent of documentation deployments.
