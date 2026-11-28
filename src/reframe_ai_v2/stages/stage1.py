from typing import Any
from reframe_ai_v2.helpers import extract_audio, extract_low_fps_video_chunks


def _stage1(input_video: str, output_audio_dir: str, output_video_dir: str, log: Any):
    log.info("stage1 is starting...")

    log.debug("starting audio extraction")
    try:
        extract_audio(input_video, output_audio_dir, log)
    except FileExistsError as e:
        log.warning(f"Audio extraction skipped: {e}")
    except Exception as e:
        log.error(f"Error occurred while extracting audio: {e}")

    log.debug("starting video chunk extraction")
    try:
        extract_low_fps_video_chunks(input_video, output_video_dir, log)
    except FileExistsError as e:
        log.warning(f"Video chunk extraction skipped: {e}")
    except Exception as e:
        log.error(f"Error occurred while extracting video chunks: {e}")

    log.info("stage1 has completed its tasks.")
