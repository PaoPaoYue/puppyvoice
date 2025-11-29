import os
from typing import Literal
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_core.rate_limiters import InMemoryRateLimiter
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.config import get_stream_writer
from langgraph.types import Send, interrupt, Command
import logging

from agent.utils import *
from agent.utils.prompts import *
from agent.utils.state import *
from agent.utils.extraction import FrameExtractor
from agent.utils.tts import tts_synthesize


logger = logging.getLogger(__name__)

__frame_extractor = FrameExtractor(CLIP_MODEL_NAME)

__interpretation_model = ChatGoogleGenerativeAI(
    api_key=GOOGLE_API_KEY,
    model=IMAGE_INTERPRETATION_MODEL, 
    temperature=INTERPRETION_TEMPERATURE,
    rate_limiter=InMemoryRateLimiter(
        requests_per_second=1,
        check_every_n_seconds=0.1, 
        max_bucket_size=10,
    )
)

__script_model = ChatGoogleGenerativeAI(
    api_key=GOOGLE_API_KEY,
    model=SCRIPT_GENERATION_MODEL, 
    temperature=GENERATION_TEMPERATURE,
    rate_limiter=InMemoryRateLimiter(
        requests_per_second=1,
        check_every_n_seconds=0.1, 
        max_bucket_size=2,
    )
).with_structured_output(
    SegmentScriptList,
    method="json_schema"
)

def frames_extraction(state: State):
    writer = get_stream_writer()
    writer((InstructionType.INFO, EXTRATION_PHASE_INSTRUCTION))
    
    working_dir = state["working_dir"]
    video_path = f"{working_dir}/{INPUT_VIDEO_FILE}"

    segments = __frame_extractor.extract(video_path, working_dir)
    writer((InstructionType.INFO, INTERPRETATION_PHASE_INSTRUCTION))
    return {"key_frames": segments}


def assign_interpretation_workers(state: State):
    return [Send("image_interpretation", {"user_prompt": state["user_prompt"], "key_frame": frame}) 
            for frame in state["key_frames"].items()]

def image_interpretation(state: InterpretationWorkerState):
    user_prompt = state["user_prompt"]
    seg, frame = state["key_frame"]
    img_base64 = frame.decode("utf-8")

    messages = [
        SystemMessage(
            content=SYSTEM_PROMPT
        ),
        HumanMessage(
            content=USER_PROMPT.format(user_prompt=user_prompt)
        ),
        HumanMessage(
            content=[
                {"type": "text",
                "text": INTERPRETATION_PROMPT.format(interpretation_word_limit=INTERPRETATION_WORD_LIMIT)},
                {
                    "type": "image",
                    "source_type": "base64",
                    "mime_type": "image/jpeg",
                    "data": img_base64,
                },
            ]
        )
    ]

    res = __interpretation_model.invoke(messages)

    return {"interpretations": {seg: res.content}}

def script_generation(state: State):
    writer = get_stream_writer()
    if state.get("revision_count", 0) == 0:
        writer((InstructionType.INFO, SCRIPT_PHASE_INSTRUCTION))
    
    user_prompt = state["user_prompt"]
    messages = [
        SystemMessage(
            content=SYSTEM_PROMPT
        ),
        HumanMessage(
            content=USER_PROMPT.format(user_prompt=user_prompt)
        ),
        HumanMessage(
            content="\n\n---\n\n".join([
                INTERPRETATION_RESULT_PROMPT.format(
                    start=start,
                    end=end,
                    description=description,
                )
                for (start, end), description in sorted(state["interpretations"].items(), key=lambda x: x[0][0])
            ])
        ),
        HumanMessage(
            content=SCRIPT_GENERATION_PROMPT.format(script_word_per_second=SCRIPT_WORD_PER_SECOND)
        )
    ] if not state.get("messages") else state["messages"]

    res: SegmentScriptList = __script_model.invoke(messages)

    update = {"script": res}
    if not state.get("messages"):
        update["messages"] = messages
    return update

def script_revision(state: State) -> Command[Literal["script_generation", "pre_voice_generation"]]:
    script_text = state["script"].to_string()
    feedback = interrupt(FEEDBACK_PHASE_INSTRUCTION.format(script=script_text))
    
    writer = get_stream_writer()
    if not feedback:
        writer((InstructionType.INFO, FEEDBACK_OK_INSTRUCTION))
        return Command(
            goto="pre_voice_generation"
        )
    else:
        writer((InstructionType.INFO, FEEDBACK_REVISION_INSTRUCTION.format(feedback=feedback)))
        return Command(
            goto="script_generation",
            update={
                "messages": [
                    AIMessage(
                        content=script_text
                    ),
                    HumanMessage(
                        content=USER_FEEDBACK_PROMPT.format(feedback=feedback)
                    )
                ],
                "revision_count": 1
            }
        )

def pre_voice_generation(state: State):
    return {}

def assign_voice_workers(state: State):
    return [Send("voice_generation", {"segment_script": seg_script}) 
            for seg_script in state["script"].segments]

def voice_generation(state: VoiceWorkerState):
    segment = state["segment_script"].segment
    script = state["segment_script"].script

    speed_ratio = TTS_DEFAULT_SPEED_RATIO

    audio_segment = tts_synthesize(
        text=script,
        speed_ratio=speed_ratio,
    )

    # 检查segment长度是否与audio_segment长度匹配，重复尝试最多2次
    for _ in range(2):
        expected_duration_ms = int((segment[1] - segment[0]) * 1000)
        actual_duration_ms = int(audio_segment.duration_seconds * 1000)
        if actual_duration_ms - expected_duration_ms > 100:  # 允许100ms的误差
            logger.warning(f"Generated audio duration ({actual_duration_ms} ms) does not match expected duration ({expected_duration_ms} ms) for segment {segment}. Adjusting speed ratio.")
            # 在当前基础上调整speed_ratio
            speed_ratio = speed_ratio * (actual_duration_ms / expected_duration_ms)
            audio_segment = tts_synthesize(
                text=script,
                speed_ratio=speed_ratio,
            )
        else:
            break

    return {"voice_segments": {segment: audio_segment}}

def merge_voice_segments(state: State):
    writer = get_stream_writer()
    writer((InstructionType.INFO, FINALIZATION_PHASE_INSTRUCTION))

    working_dir = state["working_dir"]
    voice_segments: dict[tuple[float, float], AudioSegment] = state["voice_segments"]

    voice_segments_items = sorted(voice_segments.items(), key=lambda x: x[0][0])
    max_duration_ms = voice_segments_items[-1][0][1] * 1000 + 200 

    final_audio = AudioSegment.silent(
        duration=max_duration_ms,
        frame_rate=voice_segments_items[0][1].frame_rate 
    )

    for (start_sec, end_sec), segment in voice_segments_items:
        start_ms = int(start_sec * 1000)
        final_audio = final_audio.overlay(segment, position=start_ms)
        
    final_audio.export(f"{working_dir}/{OUTPUT_AUDIO_FILE}", format="mp3", bitrate="192k")

    writer((InstructionType.COMPLETE, COMPLETE_INSTRUCTION))
    return {}

