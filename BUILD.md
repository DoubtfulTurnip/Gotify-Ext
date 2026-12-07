# Build Instructions

## Requirements

| Requirement | Version |
|---|---|
| Operating System | Windows, Linux, or macOS |
| Node.js | 22.x (download: https://nodejs.org/) |
| npm | 10.x (bundled with Node.js 22) |

## Steps

1. **Install dependencies (from the lockfile)**
   ```
   npm ci
   ```

2. **Build the extension and package the XPI**
   ```
   npm run build:xpi
   ```

The signed-ready XPI will be created at `dist/gotify-markdown.xpi`.

## What the build does

- `ng build --configuration production` — compiles TypeScript source and SCSS, bundles with webpack (Angular 21 via `@angular-builders/custom-webpack`), and outputs minified JS/CSS to `dist/gotify-ext/`
- `node build-xpi.js` — copies `src/manifest.prod.json` into the dist folder (with version substitution) and zips the result into `dist/gotify-markdown.xpi`

## Source layout

```
src/
  app/                  Angular application source (TypeScript)
  manifest.json         Development manifest
  manifest.prod.json    Production manifest (used in the XPI)
  ...
build-xpi.js            XPI packaging script
package.json            npm scripts and dependency declarations
angular.json            Angular CLI configuration
tsconfig*.json          TypeScript configuration
```
