from typing import Annotated

from fastapi import Depends

from api.download.service import DownloadService
from api.state import StateDep


def _download_service(state: StateDep) -> DownloadService:
    return state.download_service


DownloadServiceDep = Annotated[
    DownloadService,
    Depends(_download_service),
]
