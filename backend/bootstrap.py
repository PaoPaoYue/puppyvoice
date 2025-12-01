import asyncio
import time
import json
import shutil
import logging
from pathlib import Path
from typing import Optional, Any
from dataclasses import dataclass
from langgraph.types import Command

from fastapi import (
    FastAPI,
    WebSocket,
    WebSocketDisconnect,
    Query,
    File,
    UploadFile,
    HTTPException,
)
from fastapi.middleware.cors import CORSMiddleware
from starlette.websockets import WebSocketState
from starlette.responses import JSONResponse, FileResponse
import uvicorn

from agent.agent import agent
from agent.utils.prompts import *
from agent.utils import *


logger = logging.getLogger(__name__)

app = FastAPI()

# --- 1. POST 接口: 上传视频并初始化 ---
@app.post("/upload_video")
async def upload_video(video_file: UploadFile = File(...)):
    """
    接收客户端上传的视频文件，生成 thread_id，保存文件，并返回 thread_id。
    """
    try:
        thread_id = str(time.time_ns() // 1_000_000)
        working_dir = Path(f"tmp/{thread_id}")
        working_dir.mkdir(parents=True, exist_ok=True)

        with open(f"{working_dir}/{INPUT_VIDEO_FILE}", "wb") as buffer:
            shutil.copyfileobj(video_file.file, buffer)

        return JSONResponse(content={"thread_id": thread_id}, status_code=200)

    except Exception as e:
        logger.error(f"Failed to upload video file: {e}")
        # 处理可能的权限或 IO 错误
        raise HTTPException(status_code=500, detail=f"Failed to save video file: {e}")


# --- 2. GET 接口: 获取输出音频文件 ---
@app.get("/download_audio/{thread_id}")
async def download_audio(thread_id: str):
    """
    根据 thread_id，将 working_dir/final_audio.mp3 文件传给客户端。
    """
    working_dir = Path(f"tmp/{thread_id}")
    file_path = working_dir / OUTPUT_AUDIO_FILE

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Audio file not found for thread {thread_id}. Process may not be complete.",
        )

    return FileResponse(
        path=file_path, filename=OUTPUT_AUDIO_FILE, media_type="audio/mpeg"
    )


# --- 辅助函数: 发送 WebSocket 消息 ---
async def __send_ws_message(websocket: WebSocket, type: InstructionType, content: str):
    """构建并发送结构化的 WebSocket 消息。"""
    if websocket.client_state == WebSocketState.DISCONNECTED:
        logger.error("WebSocket is disconnected, cannot send message.")
        return

    try:
        message = {
            "type": type.value,
            "content": content,
        }
        logger.debug(f"Sending message: {message}")
        await websocket.send_text(json.dumps(message))
        await asyncio.sleep(0)  # 确保消息发送完成
        logger.debug(f"Message sent successfully")
    except Exception as e:
        logger.error(f"Error sending WebSocket message: {e}", exc_info=True)


# --- 3. WebSocket 接口: LangGraph 流式处理 ---
@app.websocket("/agent")
async def websocket_handler(
    websocket: WebSocket,
    thread_id: str = Query(..., min_length=1),
    user_prompt: Optional[str] = Query(None),
):
    await websocket.accept()

    working_dir = Path(f"tmp/{thread_id}")
    user_prompt = user_prompt or DEFAULT_USER_PROMPT

    config = {"configurable": {"thread_id": thread_id}}
    inputs: dict[str, Any] = {
        "working_dir": str(working_dir),
        "user_prompt": user_prompt,
    }

    done = False
    try:
        await __send_ws_message(
            websocket, InstructionType.INFO, PREPARE_PHASE_INSTRUCTION
        )
        logger.info(f"[{thread_id}] Starting LangGraph agent session.")

        while not done:
            try:
                for instruction_type, content in agent.stream(
                    inputs, config=config, stream_mode="custom"
                ):

                    await __send_ws_message(websocket, instruction_type, str(content))
                    if (
                        instruction_type == InstructionType.COMPLETE
                        or instruction_type == InstructionType.ERROR
                    ):
                        done = True
                        break

            except Exception as e:
                error_msg = ERROR_INSTRUCTION.format(error=str(e))
                await __send_ws_message(websocket, InstructionType.ERROR, error_msg)
                break

            if done:
                break

            state = agent.get_state(config=config)
            interrupt = state.interrupts[-1]
            await __send_ws_message(
                websocket, InstructionType.INTERACTION, str(interrupt.value)
            )

            try:
                feedback_json = await asyncio.wait_for(
                    websocket.receive_text(), timeout=180
                )

                feedback_data = json.loads(feedback_json)
                feedback = feedback_data.get("feedback", "").strip()

            except asyncio.TimeoutError:
                logger.warning(f"[{thread_id}] Client feedback timeout.")
                timeout_msg = f"等待超时，连接关闭。"
                await __send_ws_message(websocket, InstructionType.ERROR, timeout_msg)
                done = True
                break
            except Exception:
                logger.error(
                    f"[{thread_id}] Failed to receive or parse client feedback."
                )
                await __send_ws_message(
                    websocket,
                    InstructionType.ERROR,
                    "接收客户端反馈失败或 JSON 解析错误。",
                )
                done = True
                break

            inputs = Command(resume=feedback)

    except WebSocketDisconnect:
        logger.warning(f"[{thread_id}] WebSocket disconnected by client.")
    except Exception as e:
        logger.error(f"[{thread_id}] WebSocket error: {e}")
    finally:
        if working_dir.exists():
            # 清理临时目录，实际生产环境可能需要更安全的清理策略
            # os.rmdir(working_dir)
            pass
        if websocket.client_state != WebSocketState.DISCONNECTED:
            await websocket.close()


# --- 启动服务器 ---
if __name__ == "__main__":
    print("Server starting...")
    print("Endpoints available:")
    print("  POST /upload_video: Uploads file, returns thread_id.")
    print("  GET /download_audio/{thread_id}: Downloads the generated audio file.")
    print("  WS /agent?thread_id=...&user_prompt=...: LangGraph session.")
    uvicorn.run(app, host="0.0.0.0", port=8000)
