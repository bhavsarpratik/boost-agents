# desk-updater

Auto-update for the Desk app.

* `updater/` ships inside the app. On start and every 6 hours it fetches
  `https://updates.example.com/manifest.json` and offers the release for the
  user's channel (`stable` or `beta`) if it is newer than the running version.
* `server/` builds that manifest from `server/releases.json` when a release is
  published (`python3 -m server.releases > manifest.json`).

Versions are semver: `MAJOR.MINOR.PATCH` with an optional pre-release suffix
(`1.10.0-rc.1`). Pre-releases only go to the beta channel.

    python3 -m unittest discover -s tests
