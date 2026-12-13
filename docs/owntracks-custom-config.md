# Custom OwnTracks configuration

Open Home Assistant → Settings → Devices & services → Family Locator → Configure.
The multiline **Additional OwnTracks configuration (JSON)** field accepts either a flat JSON object or a scoped object:

```json
{
  "common": {"positions": 20},
  "ios": {"httpHeaders": "Cookie: session=REPLACE_ME\nX-Client: FamilyLocator"},
  "android": {},
  "members": {"dad": {"positions": 50}}
}
```

Priority: common < platform < member. Member keys are Family Locator member IDs (not display names). For iOS only, httpHeaders is a single string containing colon-separated headers, separated by JSON newline escapes. It is omitted on Android and when the platform is unknown. Use exact OwnTracks parameter names. See https://owntracks.org/booklet/tech/json/ for platform and version support. Extra parameters must be scalar JSON values; no arbitrary nested commands or waypoints. The server validates protected settings, syntax, header names and values, duplicate keys and size; it cannot guarantee every setting is supported by a particular app version.

The overlay is included in new setup links. It is separate from the automatic Move/Significant commands. Connection URL, identity, encryption, remote commands, monitoring, tracking intervals, adapt and regions remain managed by Family Locator. Unsupported settings may be ignored by the phone. For existing devices, opt in to remote updates. The overlay is offered once per configuration/revision on a fresh encrypted OwnTracks location report. Increment the revision to resend. Removing an overlay key does NOT reset it on the phone; send an explicit supported reset value (e.g. empty httpHeaders). Disabling remote updates does not revert prior changes.

HTTP cannot wake a silent phone; delivery is not acknowledged, and header changes that break authentication can require manual repair on the phone. Existing unencrypted phones are excluded from remote overlays. New setup link recipients can read their own effective configuration; do not share administrator credentials or use common secrets where per-device credentials suffice. Values are stored in Home Assistant config entry options (including backups), not in normal member responses or tracker attributes. Setup responses use no-store and no-referrer. Do not paste real tokens into GitHub, screenshots, or issue reports. Global/per-device settings apply only to your own authorized devices. If a reverse proxy blocks the enrollment page too, provide access to it separately; the custom headers only apply to OwnTracks requests after setup.

## Proxy authentication

See [Reverse-proxy authentication](owntracks-proxy-auth.md). HTTP headers in legacy custom JSON still work for new HTTPS setup links. Existing-device header updates now require the separate proxy authentication remote-update option; the generic remote option no longer sends headers. Dedicated authentication profiles override legacy headers. Use `unchanged` to preserve the legacy configuration behavior. Android client certificate selection is manual.
