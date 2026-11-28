"""This file defines functions and classes that can be used to interact with ffmpeg whenever required in the project"""

from pathlib import Path
import subprocess


def _check_file_exists(file_path: str) -> bool:
    """Checks if a file exists at the given path."""
    filepath = Path(file_path)
    if filepath.is_file():
        return True
    return False


def check_dir_exists(dir_path: str) -> bool:
    """Checks if a directory exists at the given path."""
    dirpath = Path(dir_path)
    if dirpath.is_dir():
        return True
    return False


def _generate_low_res_low_fps_proxy(input_video: str, output_proxy: str):
    """Generates a 480p proxy with timestamp burn-in and 3 minute segments."""
    if not _check_file_exists(input_video):
        raise FileNotFoundError(f"Input video file not found: {input_video}")
    if not check_dir_exists(output_proxy.rsplit("/", 1)[0]):
        raise FileNotFoundError(
            f"Output directory does not exist: {output_proxy.rsplit('/', 1)[0]}"
        )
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
        output_proxy,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    print(f"proxy chunk generated: {output_proxy}")


def _extract_audio(input_video: str, output_audio: str):
    """Extracts 16kHz mono audio WAV for Whisper transcription."""
    if not _check_file_exists(input_video):
        raise FileNotFoundError(f"Input video file not found: {input_video}")
    if _check_file_exists(output_audio):
        raise FileExistsError(f"Output file already exists: {output_audio}")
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
        output_audio,
    ]
    # Run the command and raise an exception if ffmpeg fails
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    print(f"✅ Audio extracted to {output_audio}")
