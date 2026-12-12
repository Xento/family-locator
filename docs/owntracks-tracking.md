# Configurable OwnTracks motion detection

Open **Settings > Devices & services > Family Locator > Configure**.

Additional triggers are opt-in. The existing zone-exit and speed triggers remain enabled by default. Enable displacement to detect slow movement within a zone, motion activity for iOS devices that provide it, and +follow events for iOS devices with a manually configured +follow region.

Displacement requires two accurate fixes 10–900 seconds apart and a distance exceeding both the configured minimum and combined accuracy radii plus 20 m. Activity detection requires accuracy of at most 50 m and a non-stationary motion activity. The configurable accuracy limit also applies. Historical points do not trigger enhanced tracking. The stop window can be configured from 2–10 minutes. No database migration or re-enrollment is required for server-side options.

OwnTracks HTTP delivers commands in a response to an incoming report; this change cannot wake a silent iPhone on demand. +follow reports can represent either entry or exit, so enabling that trigger may cause extra live tracking. This branch does not configure regions automatically, change local adapt, or synchronize the reported monitoring mode. For iOS motion data, allow Motion & Fitness access if available. The map and its unit preferences are unchanged.

Run `python -m pytest tests/test_owntracks_configurable.py` in the project test environment.
