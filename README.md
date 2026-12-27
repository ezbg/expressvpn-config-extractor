![ExpressVPN Config Extractor: every .ovpn file, in one command](assets/banner.svg)

ExpressVPN makes you download its OpenVPN files one location at a time. This script generates **all of them at once**, ready for a router, a NAS, Docker or any OpenVPN client.

## Quick start

Python 3.9 or later, nothing to install.

```
git clone https://github.com/ezbg/expressvpn-config-extractor
cd expressvpn-config-extractor
python expressvpn_extract.py
```

```
160 files in configs
```

You get files like `configs/France_Paris_france-paris-1-ca-version-2.ovpn`. Use `--out` to pick another folder.

## Connect

Import a file into OpenVPN, then enter your **manual configuration** username and password, not your account login. Find them on [expressvpn.com/setup](https://www.expressvpn.com/setup), under Advanced setup, then Manual Configuration.

## Good to know

* The script never asks for your credentials and sends nothing.
* UDP only: these servers do not accept OpenVPN over TCP.
* ExpressVPN does not offer every location for manual setups. The full list needs its app.
* The server list comes from a community project, so a server can be out of date. Empty `configs` and run the script again to refresh.

## Other VPNs

Same tool for [CyberGhost](https://github.com/ezbg/cyberghost-config-extractor) and [Surfshark](https://github.com/ezbg/surfshark-config-extractor).

## Tests

`python -m unittest`

## Credits

Servers and shared certificates come from [gluetun](https://github.com/qdm12/gluetun) (MIT), read on every run. Unofficial project, not affiliated with ExpressVPN. An active subscription is required.

If it saved you some clicking, a star helps others find it.
