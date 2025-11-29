from dataclasses import Field
from typing import Annotated, TypedDict
from pydantic import BaseModel, Field
from pydub import AudioSegment
from langchain_core.messages import AnyMessage
from operator import add

from agent.utils.prompts import SCRIPT_RESULT_PROMPT


class SegmentScript(BaseModel):
    segment: tuple[float, float] = Field(description="The video segment (start, end) in seconds")
    script: str = Field(description="The generated script for the segment")

class SegmentScriptList(BaseModel):
    segments: list[SegmentScript] = Field(description="List of segment scripts")

    def to_string(self) -> str:
        res = []
        for seg_script in self.segments:
            start, end = seg_script.segment
            res.append(SCRIPT_RESULT_PROMPT.format(
                start=start,
                end=end,
                script=seg_script.script,
            ))
        return "\n\n---\n\n".join(res)

def merge_dicts(current: dict, new_updates: dict) -> dict:
    return current | new_updates

class State(TypedDict, total=False):
    working_dir: str
    user_prompt: str
    key_frames: dict[tuple[float, float], bytes] = Field(default_factory=dict)
    interpretations: Annotated[dict[tuple[float, float], str], merge_dicts] = Field(default_factory=dict)
    revision_count: Annotated[int, add] = 0
    messages: Annotated[list[AnyMessage], add]
    script: SegmentScriptList
    voice_segments: Annotated[dict[tuple[float, float], AudioSegment], merge_dicts] = Field(default_factory=dict)


class InterpretationWorkerState(TypedDict, total=False):
    user_prompt: str
    key_frame: tuple[tuple[float, float], bytes]

class VoiceWorkerState(TypedDict, total=False):
    segment_script: SegmentScript