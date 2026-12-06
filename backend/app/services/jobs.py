"""Sync jobs that run outside an HTTP request: background tasks and the scheduler.

Each job opens its own database session (the request that triggered it is
already finished) and builds the clients it needs from the settings.
"""

import logging
from collections.abc import Callable

import httpx
from sqlalchemy.orm import Session, sessionmaker

from app.config import Settings, get_settings
from app.db.models import SyncLog
from app.db.models.enums import DataSource, SyncKind
from app.dependencies import HTTP_TIMEOUT_S, build_strava_oauth
from app.integrations.health.garmin_connect import (
    GarminApi,
    GarminConnectProvider,
    login_with_library,
)
from app.integrations.strava.client import StravaClient
from app.repositories import credentials as credentials_repo
from app.services.crypto import TokenCipher
from app.services.garmin_activity_sync import GarminActivitySyncService
from app.services.health_sync import run_provider_sync
from app.services.records import warm_cache as warm_records_cache
from app.services.strava_auth import StravaCredentialService
from app.services.strava_sync import StravaSyncService, SyncLimits

logger = logging.getLogger(__name__)


def run_strava_sync(
    session_factory: sessionmaker[Session],
    kind: SyncKind = SyncKind.MANUAL,
    limits: SyncLimits | None = None,
) -> SyncLog:
    settings = get_settings()
    with session_factory() as db, httpx.Client(timeout=HTTP_TIMEOUT_S) as http:
        credentials = StravaCredentialService(
            db, TokenCipher(settings.token_encryption_key), build_strava_oauth(settings, http)
        )
        client = StravaClient(http, access_token=credentials.get_access_token)
        return StravaSyncService(db, client, limits).run(kind)


def is_garmin_configured(settings: Settings) -> bool:
    return bool(settings.garmin_email and settings.garmin_password)


def garmin_login_once(settings: Settings) -> Callable[[], GarminApi]:
    """A function that logs in to Garmin on its first call and then reuses the client.

    Health data and activities share it, so one Garmin sync logs in only once.
    """
    client: list[GarminApi] = []  # a list so the inner function can fill it

    def login() -> GarminApi:
        if not client:
            client.append(
                login_with_library(
                    settings.garmin_email, settings.garmin_password, settings.garmin_tokenstore
                )
            )
        return client[0]

    return login


def run_garmin_sync(
    session_factory: sessionmaker[Session],
    kind: SyncKind = SyncKind.MANUAL,
    login: Callable[[], GarminApi] | None = None,
) -> SyncLog:
    """Health data first (sleep, HRV...), then activities. Returns the activities' log.

    Each part has its own sync_log entry, so a failure in one is visible and
    does not hide the result of the other.
    """
    settings = get_settings()
    login = login or garmin_login_once(settings)
    with session_factory() as db:
        run_provider_sync(
            db, GarminConnectProvider(login=login), kind, settings.garmin_initial_days
        )
        return GarminActivitySyncService(db, login).run(kind)


def run_scheduled_syncs(session_factory: sessionmaker[Session]) -> None:
    """What the scheduler runs every few hours: each configured source in turn.

    A failure in one source is recorded in its sync_log and never prevents the
    next source from running.
    """
    settings = get_settings()
    failed = False
    with session_factory() as db:
        strava_connected = credentials_repo.get_credential(db, DataSource.STRAVA) is not None
    if strava_connected:
        try:
            run_strava_sync(session_factory, SyncKind.SCHEDULED)
        except Exception:  # e.g. a manual sync already running
            failed = True
            logger.exception("Scheduled Strava sync could not run")
    if is_garmin_configured(settings):
        try:
            run_garmin_sync(session_factory, SyncKind.SCHEDULED)
        except Exception:
            failed = True
            logger.exception("Scheduled Garmin sync could not run")
    warm_records_cache(
        session_factory
    )  # new data: recompute the records now, not at the next visit
    ping_healthchecks(settings.healthchecks_url, failed)


def ping_healthchecks(url: str, failed: bool, client: httpx.Client | None = None) -> None:
    """Tell Healthchecks the scheduled run happened (référentiel R-26, SPT-06).

    The app never sends alerts itself: if the pings stop, or arrive on ``/fail``,
    Healthchecks warns FRANKS through the "Franks Ops" Telegram bot. The URL
    comes from the vault; empty = no ping (development, tests).
    """
    if not url:
        return
    try:
        http = client or httpx.Client(timeout=HTTP_TIMEOUT_S)
        http.get(url.rstrip("/") + ("/fail" if failed else ""))
    except httpx.HTTPError:
        # A missed ping is what Healthchecks watches for: nothing more to do here.
        logger.warning("Healthchecks ping failed")
