"""User-facing text for client errors."""

from ..i18n import tr

# Error kinds that the user fixes in Settings.
SETTINGS_ERRORS = frozenset({
    "auth", "auth_browser_key", "needs_key",
    "demo_limit", "demo_quota", "demo_feature", "demo_unavailable",
})

_TRANSLATED_KINDS = SETTINGS_ERRORS | {
    "plan", "too_large", "fleet_too_large", "quota", "unavailable", "unsupported",
}


def describe_error(error):
    """Return one or two sentences that say what happened and what to do."""
    kind = getattr(error, "kind", None)
    message = getattr(error, "message", None) or str(error)
    if kind in _TRANSLATED_KINDS:
        return tr(f"error_{kind}")
    if kind == "rate_limited":
        return tr("error_rate_limited", seconds=getattr(error, "retry_after", None) or 60)
    if kind == "network":
        return tr("error_network", detail=message)
    if kind == "out_of_coverage":
        return tr("out_of_coverage", detail=message)
    if kind == "no_route":
        return tr("error_no_route", detail=message)
    if kind is None:
        return message
    return tr("error_with_code", message=message, code=error.code)
