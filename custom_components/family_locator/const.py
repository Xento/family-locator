"""Constants for Family Locator."""

DOMAIN = "family_locator"
STORAGE_KEY = "family_locator.members"
STORAGE_VERSION = 1
DB_DIR = "family_locator"
DB_FILE = "points.db"

SIGNAL_MEMBER_UPDATED = "family_locator_member_updated_{}"
SIGNAL_MEMBER_ADDED = "family_locator_member_added"

CONF_RETENTION_DAYS = "retention_days"
CONF_MOVE_SPEED_MPH = "move_speed_mph"
CONF_CRASH_CHECK = "crash_check"
CONF_OWNTRACKS_CUSTOM = "owntracks_custom_config"
CONF_OWNTRACKS_CUSTOM_REMOTE = "owntracks_custom_remote"
CONF_OWNTRACKS_CUSTOM_REVISION = "owntracks_custom_revision"
CONF_PROXY_AUTH_MODE = "proxy_auth_mode"
CONF_PROXY_AUTH_USER = "proxy_auth_user"
CONF_PROXY_AUTH_PASSWORD = "proxy_auth_password"
CONF_PROXY_AUTH_HEADERS = "proxy_auth_headers"
CONF_PROXY_AUTH_MEMBERS = "proxy_auth_members"
CONF_PROXY_AUTH_REMOTE = "proxy_auth_remote"
DEFAULT_RETENTION_DAYS = 90
DEFAULT_MOVE_SPEED_MPH = 15
DEFAULT_CRASH_CHECK = True

INVITE_HOURS = 24
STOP_MINUTES = 4            # below walking speed this long -> back to battery-saver
TRACKING_DEFAULTS = {
    "tracking_zone_exit": True,
    "tracking_follow": False,
    "tracking_activity": False,
    "tracking_displacement": False,
    "tracking_min_distance": 60,
    "tracking_max_accuracy": 100,
    "tracking_stop_minutes": STOP_MINUTES,
    "live_follow_setup": True,
    "live_follow_existing": False,
    "live_follow_radius": 100,
    "live_interval": 5,
    "live_displacement": 15,
    "live_android_interval": 2,
    "live_stale_seconds": 30,
    "live_companion_request": False,
}
TRACKING_RANGES = {
    "tracking_min_distance": (20, 500),
    "tracking_max_accuracy": (10, 200),
    "tracking_stop_minutes": (2, 10),
    "live_follow_radius": (50, 500),
    "live_interval": (2, 60),
    "live_displacement": (5, 100),
    "live_android_interval": (1, 60),
    "live_stale_seconds": (10, 300),
}
STALE_MINUTES = 35          # no report this long while moving -> "no signal"
BACKFILL_SECONDS = 300      # point delivered this late -> backfilled
WATCH_DEFAULT_MINUTES = 15
RECHECK_SECONDS = 30 * 60   # parked and quiet this long -> wake the phone's Home Assistant app
ANSWER_SECONDS = 5 * 60     # no answer within this -> "No signal" (or "Phone dead" if battery <= 5%)

MODE_SIGNIFICANT = 1
MODE_MOVE = 2

STATUS_LIVE = "live"
STATUS_ONLINE = "online"
STATUS_STATIONARY = "stationary"
STATUS_NO_SIGNAL = "no_signal"
STATUS_PHONE_DEAD = "phone_dead"
STATUS_LOCATION_OFF = "location_off"
STATUS_WAITING = "waiting_for_phone"

SOURCE_OWNTRACKS = "owntracks"  # otherwise a source is a device_tracker entity id
SOURCE_FINDMY = "findmy"  # Apple Find My, signed in by the person themselves
SILENT_SECONDS = 12 * 3600  # trackers we can't wake (Google Maps): this long without news -> "No signal"
