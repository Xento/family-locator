# Reverse-proxy authentication (OwnTracks HTTP)

Configure the integration in Settings > Devices & services > Family Locator > Configure.

Choose the default authentication mode: unchanged (legacy custom JSON), none, HTTP Basic Auth, iOS HTTP headers, or Android client certificate. Basic Auth uses the actual proxy username/password; Family Locator identifies the member by its unique webhook, not the Basic username. Header mode accepts one header per line, including Cookie, Authorization: Bearer, or CF-Access service-token headers. Header mode is iOS only. Basic and header modes are exclusive to avoid conflicting Authorization headers. Mixed iOS/Android households can set member overrides by ID:

```json
{
  "dad": {"mode": "headers", "headers": "Cookie: session=REPLACE_ME"},
  "mom": {"mode": "basic", "username": "phone-mom", "password": "REPLACE_ME"},
  "child": {"mode": "mtls"}
}
```

Android mTLS: OwnTracks 2.5.2 or newer supports HTTPS client certificates. Import a PKCS#12 certificate into Android's credential store and select it manually in OwnTracks. Family Locator does not import, store or transmit certificate private keys or certificate passwords. iOS HTTP mTLS is not supported. The proxy must be configured separately; the setup link must be accessible to the browser. The Android setup page displays the certificate instructions. No TLS validation bypass is supported.

All explicit proxy modes and legacy nonempty headers require HTTPS. Setup link recipients can read their own credentials; the HTTPS response is not payload-encrypted and a terminating relay/proxy can see it. Use restricted per-device credentials, not admin passwords. Credentials live in HA config entry options/backups. They are never added to member-info responses or tracker attributes. The invitation is a bearer secret; share it privately. Use direct trusted HTTPS rather than an untrusted relay.

Remote authentication changes are disabled by default and separate from generic remote configuration. Only existing encrypted OwnTracks devices with a fresh report are eligible. Explicit basic/header/none profiles are offered once per revision. Increment the existing custom configuration revision to retry. mTLS setup remains manual. For legacy JSON headers, enable the dedicated remote authentication option while leaving the mode unchanged; only the header field is then offered. Generic remote configuration alone no longer sends HTTP headers. Removing a profile does not reset a device; explicitly choose none if you intend to clear Basic Auth and iOS headers. Android certificate selection must also be cleared manually when no longer needed. A bad credential may disconnect the phone and require manual repair. No delivery acknowledgement is claimed. Basic credentials are independent from OwnTracks payload encryption.

References: https://owntracks.org/booklet/tech/http/ and https://github.com/owntracks/android/issues/1793.
