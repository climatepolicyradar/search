import datetime
import os
import shutil
import tempfile
from collections.abc import AsyncGenerator, Generator
from contextlib import asynccontextmanager
from pathlib import Path

import httpx2
import pytest
import requests as req
from fastapi import FastAPI
from vespa.application import Vespa
from vespa.deployment import VespaDocker

from api.main import create_app
from api.state import State
from search.engines.dev_vespa import Settings
from tests.e2e.feeder import VespaFeeder
from tests.e2e.vespa import _PORT, _TEST_SETTINGS, VESPA_APP_DIR


def _vespa_ready() -> bool:
    try:
        return (
            req.get(
                f"{_TEST_SETTINGS.vespa_endpoint}state/v1/health", timeout=2
            ).status_code
            == req.codes.ok
        )
    except Exception:
        return False


def _validation_overrides() -> str:
    """
    Blanket schema-change allowance for the throwaway e2e application.

    The fixture reuses an already-running container when it finds one, so a
    schema change that alters indexing (e.g. a new linguistics profile on
    `title`) is rejected against the previously deployed app unless it is
    allowed here.
    """
    until = datetime.date.today() + datetime.timedelta(days=25)
    return (
        "<validation-overrides>\n"
        f'    <allow until="{until.isoformat()}">indexing-change</allow>\n'
        f'    <allow until="{until.isoformat()}">field-type-change</allow>\n'
        "</validation-overrides>\n"
    )


@pytest.fixture(scope="session")
def vespa_app() -> Generator[Vespa, None, None]:
    remove_container = bool(os.environ.get("TEST_VESPA_REMOVE_CONTAINER"))
    vespa_docker = None
    app_dir = None

    if _vespa_ready():
        app = Vespa(url="http://localhost", port=_PORT)
    else:
        app_dir = Path(tempfile.mkdtemp())
        shutil.copytree(VESPA_APP_DIR / "schemas", app_dir / "schemas")
        shutil.copytree(
            VESPA_APP_DIR / "lucene-linguistics", app_dir / "lucene-linguistics"
        )
        shutil.copytree(VESPA_APP_DIR / "rules", app_dir / "rules")
        shutil.copytree(VESPA_APP_DIR / "search", app_dir / "search")
        shutil.copy(
            Path(__file__).parent / "vespa_test_services.xml", app_dir / "services.xml"
        )
        (app_dir / "validation-overrides.xml").write_text(_validation_overrides())
        vespa_docker = VespaDocker(port=_PORT)
        app = vespa_docker.deploy_from_disk(
            application_name="searchtestvespae2e",
            application_root=app_dir,
            max_wait_application=600,
        )

    try:
        yield app
    finally:
        if remove_container and vespa_docker and vespa_docker.container:
            vespa_docker.container.remove(force=True)
        if app_dir is not None:
            shutil.rmtree(app_dir, ignore_errors=True)


@pytest.fixture(autouse=True)
def clean_docs(vespa_app: Vespa) -> Generator[None]:
    """Delete all documents after each test for isolation."""
    yield
    vespa_app.delete_all_docs(
        content_cluster_name="search-production",
        schema="documents",
    )


@pytest.fixture(scope="session")
def e2e_settings() -> Settings:
    return _TEST_SETTINGS


@pytest.fixture(scope="function")
def feeder(vespa_app: Vespa, e2e_settings: Settings) -> Generator[VespaFeeder]:
    """Feeds rows into the local e2e Vespa, and deletes them again after the test."""
    with httpx2.Client(timeout=30) as client:
        feeder = VespaFeeder(endpoint=str(e2e_settings.vespa_endpoint), httpx=client)
        try:
            yield feeder
        finally:
            feeder.remove_fed()


@pytest.fixture(scope="function")
def app(vespa_app: Vespa, e2e_settings: Settings) -> FastAPI:
    """The real app over the local e2e Vespa, so `test_client` is too."""

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
        async with State.create(settings=e2e_settings) as state:
            app.state.deps = state
            yield

    return create_app(lifespan=lifespan)
