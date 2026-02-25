from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
import secrets

from ..utils.excel_builder import export_messages_to_xlsx

router = APIRouter()
security = HTTPBasic()

USERNAME = "savinadmin"
PASSWORD = "savin54321"


def require_basic_auth(credentials: HTTPBasicCredentials = Depends(security)):
    ok_user = secrets.compare_digest(credentials.username, USERNAME)
    ok_pass = secrets.compare_digest(credentials.password, PASSWORD)

    if not (ok_user and ok_pass):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized",
            headers={"WWW-Authenticate": "Basic"},
        )
    return True


@router.get("/excel", dependencies=[Depends(require_basic_auth)])
def export_excel():
    path = export_messages_to_xlsx()
    return FileResponse(
        path=path,
        filename=path.split("/")[-1],
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
