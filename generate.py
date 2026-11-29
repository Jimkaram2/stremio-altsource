#!/usr/bin/env python3
"""Build an AltStore/SideStore source (apps.json) for Stremio's official sideload IPAs.

Version list comes from https://stremio-ipa.vercel.app/api/archive; the IPAs themselves
are Stremio's own files on dl.strem.io.
"""
import json
import urllib.request

ARCHIVE = "https://stremio-ipa.vercel.app/api/archive"
IPA_URL = "https://dl.strem.io/apple/{v}b{b}/ios/stremio_iOS.ipa"
UA = {"User-Agent": "stremio-altsource/1.0"}
ICON = "https://i.imgur.com/ykZuH0r.png"


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.load(r)


def ipa_size(url):
    req = urllib.request.Request(url, headers=UA, method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return int(r.headers.get("Content-Length") or 0) or None
    except Exception:
        return None


def main():
    builds = get_json(ARCHIVE)
    versions = []
    for b in builds:
        url = IPA_URL.format(v=b["version"], b=b["buildVersion"])
        size = ipa_size(url)
        if not size:
            print("skip (no IPA):", b["version"], b["buildVersion"])
            continue
        entry = {
            "version": b["version"],
            "buildVersion": str(b["buildVersion"]),
            "date": b["date"],
            "localizedDescription": b.get("localizedDescription") or f"Stremio {b['version']}",
            "downloadURL": url,
            "size": size,
        }
        if b.get("minOSVersion"):
            entry["minOSVersion"] = b["minOSVersion"]
        versions.append(entry)
    if not versions:
        raise SystemExit("no versions found; leaving apps.json unchanged")

    latest = versions[0]
    app = {
        "name": "Stremio",
        "bundleIdentifier": "com.stremio.pal",
        "developerName": "Stremio",
        "subtitle": "Freedom to stream.",
        "localizedDescription": "Stremio is a video streaming organizer for movies, series, live TV and web channels. Official sideload IPA from dl.strem.io.",
        "iconURL": ICON,
        "tintColor": "#7055D9",
        "category": "entertainment",
        "versions": versions,
        # Legacy top-level fields for older AltStore / SideStore / other sideloaders
        "version": latest["version"],
        "versionDate": latest["date"],
        "versionDescription": latest["localizedDescription"],
        "downloadURL": latest["downloadURL"],
        "size": latest["size"],
        "appPermissions": {"entitlements": [], "privacy": {}},
    }
    source = {
        "name": "Stremio (Unofficial Source)",
        "identifier": "io.github.jimkaram2.stremio",
        "subtitle": "Official Stremio IPAs, as an AltStore/SideStore source.",
        "description": "Unofficial source. Not affiliated with Stremio. IPAs are downloaded directly from dl.strem.io.",
        "iconURL": ICON,
        "website": "https://github.com/Jimkaram2/stremio-altsource",
        "tintColor": "#7055D9",
        "featuredApps": ["com.stremio.pal"],
        "apps": [app],
        "news": [],
    }
    with open("apps.json", "w") as f:
        json.dump(source, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"wrote apps.json with {len(versions)} versions; latest {latest['version']} ({latest['buildVersion']})")


if __name__ == "__main__":
    main()
