"""This file defines functions and classes that can be used to interact with ffmpeg whenever required in the project"""

from reframe_ai_v2.exceptions import AudioFileExistsError, VideoChunksExistsError
from typing import Any
from pathlib import Path
import subprocess


def _check_file_exists(file_path: str) -> bool:
    """Checks if a file exists at the given path."""
    filepath = Path(file_path)
    if filepath.is_file():
        return True
    return False


def _check_dir_exists(dir_path: str) -> bool:
    """Checks if a directory exists at the given path."""
    dirpath = Path(dir_path)
    if dirpath.is_dir():
        return True
    return False


def _check_dir_is_empty(dir_path: str) -> bool:
    """Checks if a directory is empty at the given path."""
    dirpath = Path(dir_path)
    if dirpath.is_dir() and not any(dirpath.iterdir()):
        return True
    return False


def _generate_low_res_low_fps_proxy(input_video: str, output_dir: str, log: Any) -> str:
    """Generates a 480p proxy with timestamp burn-in and 3 minute segments."""
    # check if input video exists
    if not _check_file_exists(input_video):
        raise FileNotFoundError(f"Input video file not found: {input_video}")
    # creating individial output directory for each input video
    input_filename = input_video.split("/")[-1].split(".")[0]
    output_dir = f"{output_dir}/{input_filename}"
    if _check_dir_exists(output_dir):
        raise VideoChunksExistsError(
            f"Output directory already exists: {output_dir}", output_dir
        )
    # create the output directory
    Path(output_dir).mkdir()
    # creating check filename template for ffmpeg to generate proxy chunks
    chunk_filename = Path(output_dir) / (input_filename + "_proxy_%03d.mp4")
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        input_video,
        "-vf",
        "fps=1,scale=-2:480,drawtext=text='%{pts\\:hms}':x=10:y=10:fontsize=24:box=1",
        "-f",
        "segment",
        "-segment_time",
        "180",
        "-reset_timestamps",
        "0",
        chunk_filename,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    log.debug(f"proxy chunk generated in: {output_dir}")
    return output_dir


def _extract_audio(input_video: str, output_dir: str, log: Any) -> str:
    """Extracts 16kHz mono audio WAV for Whisper transcription."""
    if not _check_file_exists(input_video):
        raise FileNotFoundError(f"Input video file not found: {input_video}")
    # creating individial output directory for each input video
    input_filename = input_video.split("/")[-1].split(".")[0]
    output_dir = f"{output_dir}/{input_filename}"
    if _check_dir_exists(output_dir):
        raise AudioFileExistsError(
            f"Output directory already exists: {output_dir}", output_dir
        )
    # create the output directory
    Path(output_dir).mkdir()
    audio_filename = f"{output_dir}/audio.wav"
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        input_video,
        "-vn",
        "-acodec",
        "pcm_s16le",
        "-ar",
        "16000",
        "-ac",
        "1",
        audio_filename,
    ]
    # Run the command and raise an exception if ffmpeg fails
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    log.debug(f"Audio extracted to {output_dir}")
    return output_dir
