from reframe_ai_v2.exceptions import AudioFileExistsError, VideoChunksExistsError
from typing import Any
from reframe_ai_v2.helpers import extract_audio, extract_low_fps_video_chunks
from typing import TypedDict


class _stage1response(TypedDict):
    video_ouput_dir: str
    audio_output_dir: str


def _stage1(
    input_video: str, output_audio_dir: str, output_video_dir: str, log: Any
) -> _stage1response:
    log.info("stage1 is starting...")

    log.debug("starting audio extraction")
    audio_out = ""
    try:
        audio_out = extract_audio(input_video, output_audio_dir, log)
    except AudioFileExistsError as e:
        audio_out = e.output_dir
        log.warning(f"Audio extraction skipped: {e}")
    except Exception as e:
        log.error(f"Error occurred while extracting audio: {e}")

    log.debug("starting video chunk extraction")
    video_out = ""
    try:
        video_out = extract_low_fps_video_chunks(input_video, output_video_dir, log)
    except VideoChunksExistsError as e:
        video_out = e.chunk_dir
        log.warning(f"Video chunk extraction skipped: {e}")
    except Exception as e:
        log.error(f"Error occurred while extracting video chunks: {e}")

    log.info("stage1 has completed its tasks.")
    return _stage1response(video_ouput_dir=video_out, audio_output_dir=audio_out)
