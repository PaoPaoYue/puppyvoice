import os

INPUT_VIDEO_FILE = "input.mp4"
OUTPUT_AUDIO_FILE = "output.mp3"

# --------------------
# 参数配置
# --------------------
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

SAVE_INTERMEDIATE = os.getenv("SAVE_INTERMEDIATE", "False").lower() == "true"

CLIP_MODEL_NAME = os.getenv("CLIP_MODEL_NAME", "ViT-B/32")
FRAME_PER_SECOND = int(os.getenv("FRAME_PER_SECOND", 6))          # 每秒抽取的帧数
MIN_SEGMENT_SECONDS = float(os.getenv("MIN_SEGMENT_SECONDS", 0.5))  # 最小时间段长度（秒）
SEGMENT_DIFF_THRESHOLD = float(os.getenv("SEGMENT_DIFF_THRESHOLD", 0.30))  # 时间段切割的 embedding 差异阈值

IMAGE_INTERPRETATION_MODEL = os.getenv("IMAGE_INTERPRETATION_MODEL", "gemini-2.5-flash")
INTERPRETATION_WORD_LIMIT = int(os.getenv("INTERPRETATION_WORD_LIMIT", 100))  # 每个时间段的图片描述字数限制
INTERPRETION_TEMPERATURE = float(os.getenv("INTERPRETATION_TEMPERATURE", 1.0))

SCRIPT_GENERATION_MODEL = os.getenv("SCRIPT_GENERATION_MODEL", "gemini-2.5-flash")
SCRIPT_WORD_PER_SECOND = int(os.getenv("SCRIPT_WORD_PER_SECOND", 5))  # 每秒独白脚本的字数限制
GENERATION_TEMPERATURE = float(os.getenv("GENERATION_TEMPERATURE", 0.7))

TTS_UID = os.getenv("TTS_UID", "")
TTS_APPID = os.getenv("TTS_APPID", "")
TTS_ACCESS_TOKEN = os.getenv("TTS_ACCESS_TOKEN", "")
TTS_CLUSTER = os.getenv("TTS_CLUSTER", "")
TTS_HOST = "openspeech.bytedance.com"
TTS_API_URL = f"https://{TTS_HOST}/api/v1/tts"
TTS_HEADER = {"Authorization": f"Bearer;{TTS_ACCESS_TOKEN}"}
TTS_VOICE_TYPE_XIONGER = "zh_male_xionger_mars_bigtts"
TTS_DEFAULT_SPEED_RATIO = float(os.getenv("TTS_SPEED_RATIO", 1.2))
TTS_DEFAULT_VOLUME_RATIO = float(os.getenv("TTS_VOLUME_RATIO", 1.0))
TTS_DEFAULT_PITCH_RATIO = float(os.getenv("TTS_PITCH_RATIO", 0.8))