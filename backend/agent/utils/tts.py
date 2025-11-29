import base64
import json
import uuid
import requests
import io
from pydub import AudioSegment

from langchain_core.rate_limiters import InMemoryRateLimiter

from agent.utils import *

__voice_generation_rate_limiter = InMemoryRateLimiter(
    requests_per_second=3,
    check_every_n_seconds=0.1, 
    max_bucket_size=10,
)

def tts_synthesize(text: str,
        voice_type: str = TTS_VOICE_TYPE_XIONGER,
        speed_ratio: float = TTS_DEFAULT_SPEED_RATIO,
        volume_ratio: float = TTS_DEFAULT_VOLUME_RATIO,
        pitch_ratio: float = TTS_DEFAULT_PITCH_RATIO) -> AudioSegment:

    request_json = {
        "app": {
            "appid": TTS_APPID,
            "token": TTS_ACCESS_TOKEN,
            "cluster": TTS_CLUSTER
        },
        "user": {
            "uid": TTS_UID
        },
        "audio": {
            "voice_type": voice_type,
            "encoding": "mp3",
            "speed_ratio": speed_ratio,
            "volume_ratio": volume_ratio,
            "pitch_ratio": pitch_ratio,
        },
        "request": {
            "reqid": str(uuid.uuid4()),  # 自动生成唯一请求 ID
            "text": text,
            "text_type": "plain",
            "operation": "query",
        }
    }

    __voice_generation_rate_limiter.acquire(blocking=True)

    resp = requests.post(TTS_API_URL, json.dumps(request_json), headers=TTS_HEADER)
    result = resp.json()
    if "data" in result:
        mp3_bytes = base64.b64decode(result["data"])
        return AudioSegment.from_file(io.BytesIO(mp3_bytes), format="mp3")
    return None

