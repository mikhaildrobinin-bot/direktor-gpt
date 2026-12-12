import os
import subprocess
from pathlib import Path
from threading import Lock
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
router = APIRouter()
busy = Lock()


class Narration(BaseModel):
    text: str = Field(min_length=1, max_length=12000)
    voice: Literal["kseniya", "xenia", "baya", "aidar", "eugene", "Serena",
                   "Vivian", "Ryan", "Aiden", "Milena", "Yuri", "Yuri (Enhanced)"] = "kseniya"
    speed: float = Field(default=0.96, ge=0.65, le=1.5)
    pause: float = Field(default=0.30, ge=0, le=2)
    format: Literal["mp3", "wav"] = "mp3"


@router.post("/agents/marketolog/golos")
def narrate(data: Narration):
    if not data.text.strip():
        raise HTTPException(422, "Введите текст.")
    home = Path(os.environ.get("GOLOS_HOME") or ROOT).expanduser().resolve()
    if not (home / "golos.py").is_file():
        raise HTTPException(503, "Укажите папку с golos.py в GOLOS_HOME и перезапустите панель.")
    if not busy.acquire(blocking=False):
        raise HTTPException(429, "Голос занят. Дождитесь окончания синтеза.")
    try:
        folder = ROOT / "outputs"
        folder.mkdir(exist_ok=True)
        dst = folder / f"golos-{data.voice.split()[0]}-{uuid4().hex}.{data.format}"
        subprocess.run(
            ["/usr/bin/python3", "golos.py", str(dst), "--voice", data.voice,
             "--speed", str(data.speed), "--pause", str(data.pause)],
            cwd=home, input=data.text.encode("utf-8"), capture_output=True,
            check=True, timeout=600,
        )
        if dst.stat().st_size <= 44:
            raise OSError("Empty audio")
        return FileResponse(dst, filename=dst.name, headers={"Cache-Control": "no-store"})
    except (OSError, subprocess.SubprocessError) as error:
        raise HTTPException(503, f"Не удалось озвучить голосом {data.voice}. Проверьте модель и попробуйте тот же голос в Golos.app на Mac.") from error
    finally:
        busy.release()
