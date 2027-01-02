<div align="center">

<img src="src/assets/logo-128.png" width="88" alt="Gotify Notifications logo">

# Gotify Apps

**Independent clients for your self-hosted Gotify notifications.**

[![Latest suite release](https://img.shields.io/github/v/release/DoubtfulTurnip/Gotify-Apps?filter=suite-v%2A&label=suite%20release)](https://github.com/DoubtfulTurnip/Gotify-Apps/releases/latest)
[![CI](https://github.com/DoubtfulTurnip/Gotify-Apps/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/DoubtfulTurnip/Gotify-Apps/actions/workflows/ci.yml)
![Firefox and LibreWolf](https://img.shields.io/badge/browser-Firefox%20%7C%20LibreWolf-6b65b9)
[![Android release](https://img.shields.io/github/v/release/DoubtfulTurnip/Gotify-Apps?filter=android-v%2A&label=Android%20release)](https://github.com/DoubtfulTurnip/Gotify-Apps/releases/latest)

[Download all apps](https://github.com/DoubtfulTurnip/Gotify-Apps/releases/latest) · [Setup guide](#connect-to-your-server) · [Report an issue](https://github.com/DoubtfulTurnip/Gotify-Apps/issues)

</div>

An unofficial collection of clients for [Gotify](https://gotify.net/). Connect to your **own server** with a client token; no additional service or hardcoded server address is required. Gotify Apps is not affiliated with the official Gotify project.

## Downloads

**[Get Gotify Apps](../../releases/latest)**. The latest suite release contains both signed applications in one place.

| App | Platform | Download and guide |
| :--- | :--- | :--- |
| Gotify Notifications | Firefox and LibreWolf | Choose the signed `.xpi` · [Setup](#connect-to-your-server) |
| Gotify Ext for Android | Android 8.0+ | Choose the signed `.apk` · [Android guide](android/README.md) |

The suite has its own version and includes the current independently versioned apps.
Each retains its native identifier, signing key and update compatibility. The suite
contains the exact signed assets from the original app releases, not newly signed
copies. SHA-256 checksums and a manifest are included. Older releases and their
download URLs remain available for compatibility. See the [release and maintenance guide](docs/RELEASING.md).

## Browser extension

A streamlined browser notification inbox, with secure setup, background recovery and a compact app filter bar.

| Compact inbox | Image and privacy settings | Secure setup |
| :---: | :---: | :---: |
| <img src="docs/images/inbox.png" width="320" alt="Compact dark notification inbox with application filters and unread counts"> | <img src="docs/images/settings.png" width="320" alt="Device-local automatic image loading in settings"> | <img src="docs/images/setup.png" width="320" alt="First-run connection form with server address and masked client token"> |

*Screenshots use synthetic messages and an example server.*

## Contents

- [Downloads](#downloads)
- [Browser extension features](#features)
- [Native Android](#native-android)
- [Installation](#installation)
- [Connect to your server](#connect-to-your-server)
- [Instant notifications](#instant-notifications-server-administrators)
- [Connection status and catch-up](#connection-status-and-catch-up)
- [Markdown](#markdown)
- [Building from source](#building-from-source)
- [Release and versioning](docs/RELEASING.md)
- [Contributing and security](#contributing-and-security)
- [Credits](#credits-and-licensing)

## Features

- **Simple inbox**: newest messages first, expandable details, and a compact application bar with live unread counts.
- **One-click unread management**: mark all notifications read, or select an application and mark its unread messages read, including older messages not loaded on screen. Nothing is deleted.
- **Remembered sorting and pins**: sort by newest, oldest, priority or unread first; your choice is kept on this device. Pin favourite applications to keep them in the filter bar even when there are no unread messages.
- **Display options**: manage optional search and filters, priority emphasis, application grouping, quick actions and hidden previews from the Settings drawer. These are off by default.
- **Reliable notifications**: automatically reconnects after losing the live stream and checks for missed messages in the background every minute while the browser is running. The badge and unread IDs survive restarts, without storing message content.
- **Secure setup**: access is granted to the selected server, not every website. Separate message-access and real-time connection checks; exact, copyable server configuration where needed.
- **Markdown and actions**: rich formatting, per-message or optional automatic image loading, copy and safe HTTP(S) links. Deleting messages requires confirmation.
- **Multiple servers**: independent status and unread counts; resizable pop-out window.



## Installation

1. Download the Mozilla-signed XPI from the [releases](../../releases) page.
2. Open Firefox or LibreWolf, go to `about:addons`, and choose **Install Add-on From File**.
3. Open Gotify Notifications from the toolbar.

Keep extension signature verification enabled. For local development only, load the unpacked manifest temporarily through `about:debugging#/runtime/this-firefox`.

## Connect to your server

1. Enter your Gotify server address. HTTPS is recommended; insecure HTTP requires an explicit acknowledgement.
2. Use a Gotify **client token** (preferred), or username and password to create one. Browser access is requested for the selected host. The extension saves the client token locally, not your password.
3. Select **Test connection**. The extension checks authenticated message access and the real-time stream separately.
4. Finish setup when both work. If only message access works, choose **Continue with periodic checks** or enable the real-time stream as described below.

Existing connections are preserved on update. If your browser asks for server access again, use the extension's **Grant access** control. It does not need your token again.

### Instant notifications (server administrators)

If your server requires origin configuration, open **Server connection settings (administrator)** in the wizard. It detects the extension's per-profile origin and generates exact entries for Gotify 2.x or 3.x. If the server version cannot be detected, select it manually.

Merge the generated entries into your existing Gotify configuration, retaining other allowed origins, HTTP methods and headers. Restart Gotify and test again. Gotify 2.x uses YAML configuration; Gotify 3.x uses environment variables. See [Gotify's configuration reference](https://gotify.net/docs/config).

Do not allow all web origins or use a wildcard to solve a connection failure. A browser extension's stable add-on ID is different from its per-profile internal origin. The generated configuration is specific to this installation.

The extension uses token-authenticated requests, rejects unexpected HTTP redirects and does not send session cookies. Gotify's WebSocket protocol requires a client token in the stream URL; keep the connection encrypted with HTTPS/WSS and avoid logging sensitive query strings.

## Connection status and catch-up

- **Live**: connected to the real-time stream.
- **Periodic checks**: authenticated message checks are working, but a live connection is absent or explicitly disabled.
- **Catching up**: more pages of missed messages are being recovered.
- **Offline / Sign-in required / Permission needed**: action or reconnection is required. Existing messages and unread state aren't silently cleared.

When a live stream drops, the extension retries with increasing delays (capped at one minute) and uses the same authenticated REST checks to reconcile missed message IDs. Catch-up continues over multiple bounded batches. When the browser is closed, it cannot receive notifications; it catches up after the next startup. An existing server's first successful synchronisation establishes a baseline rather than marking all historical messages unread.

Opening the inbox alone does not clear the badge. **All** shows the complete inbox. Select an application icon to filter its messages, and choose **Mark app read** to clear that application's unread count. **Mark all read** clears all unread notifications for the current server selection, including those not loaded on screen. Newly arriving notifications remain unread. This never deletes messages from Gotify. Unread state is local to this browser profile; existing unread counts are retained on upgrade, while application details for older notifications are recovered in bounded batches.

Pinned applications store only server and application IDs in this browser profile. Use **Pin apps** to pin or unpin without changing unread state. Previous message pins are preserved but no longer displayed. [View the pinned application controls](docs/images/pinned.png). Sorting applies to notifications currently loaded and is remembered across popup and detached-window sessions.

## Markdown

Send messages with the Gotify extra `client::display.contentType` set to `text/markdown`. Markdown, code, plain HTTP(S) links and the Gotify notification image extras are supported. Remote message images are click-to-load by default. To load images automatically when opening a notification, select **Settings → Privacy and images → Load images automatically**. Your choice is saved in this browser profile only; collapsed messages do not fetch their images. External image hosts may learn when an image is requested. Turn the setting off at any time to restore click-to-load. The extension never forwards your Gotify client token to image hosts.

## Native Android

The native app is based on upstream Gotify Android. It uses a separate application identity, Android Keystore-protected tokens, per-server state, live and periodic checks, local unread counts and application pins. Hardware-emulator CI on Android API 30, 35 and 36 verified token setup, Markdown, missed-message recovery, app filtering, mark-read, pinned apps, independent server counts, system-notification navigation, process restart and optional grouping/actions using synthetic messages. For release status and known limitations, use the Android release and guide links above.

| Setup | Inbox | Application pins |
| :---: | :---: | :---: |
| <img src="android/docs/images/setup.png" width="240" alt="Gotify Ext Android setup with server address field"> | <img src="android/docs/images/inbox.png" width="240" alt="Android notification inbox with clean Markdown preview"> | <img src="android/docs/images/pins.png" width="240" alt="Android app filter with pinned application and unread count"> |

*Actual Android emulator screenshots use synthetic test data only.*

See the [Android guide](android/README.md) and [cross-platform feature contract](android/PARITY.md) for verified capabilities and known limitations. Do not install a debug APK as a daily-use release.
## Building from source

Requires Node.js 22 or newer supported by the Angular version in the lockfile.

```sh
npm ci
npm test -- --watch=false --browsers=ChromeHeadless
npm run build:xpi
```

Local builds are unsigned. The existing Mozilla submission workflow produces the signed release after review; do not disable browser signature verification.

See [BUILD.md](BUILD.md) for more details.

## Contributing and security

- Use the [issue tracker](https://github.com/DoubtfulTurnip/Gotify-Apps/issues) for reproducible bugs and feature requests. Include the extension and server versions, browser, and redacted error details.
- Run the test suite and build before opening a pull request. Never include real client tokens, URLs, notification content or browser profiles in test fixtures or issue reports.
- For suspected security issues, use GitHub's [private vulnerability reporting](https://github.com/DoubtfulTurnip/Gotify-Apps/security) where available; do not post sensitive details publicly.
- The extension's browser permission prompt is scoped to the selected server. It does not request unrestricted server-side CORS or transmit credentials to unrelated hosts.

## Credits and licensing

The browser extension is a fork of [StewartThomson/Gotify-Ext](https://github.com/StewartThomson/Gotify-Ext), originally created by Stewart Thomson. The upstream browser source is credited; its licensing remains unresolved. Neither app is affiliated with the official Gotify project.

The artwork comes from [gotify/logo](https://github.com/gotify/logo) and is distributed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). The original Go gopher was designed by [Renée French](https://reneefrench.blogspot.com/). The upstream logo project also credits Choi Wong and Pander Musubi for the notification icon. The extension uses browser-icon-sized copies of the artwork.

The native Android subtree is based on the MIT-licensed [gotify/android](https://github.com/gotify/android) project, copyright © 2018 Gotify and its contributors. Its [original MIT licence](android/LICENSE) and exact [source provenance](android/UPSTREAM.md) are preserved. No repository-wide licence is asserted.

No repository-wide software licence is declared for the browser extension or its upstream repository. The artwork licence applies to the artwork only, not the extension source code. Dependencies retain their respective licences.

## Maintainer note

I build and maintain this primarily for my own use, with substantial help from AI. I share it in the hope it may be useful to others; feedback is welcome.
