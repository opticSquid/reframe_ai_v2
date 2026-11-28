"""This file defines functions and classes that can be used to interact with ffmpeg whenever required in the project"""

import subprocess


def generate_low_res_low_fps_proxy(input_video: str, output_proxy: str):
    """Generates a 480p proxy with timestamp burn-in and 3 minute segments."""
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


def extract_audio(input_video, output_audio):
    """Extracts 16kHz mono audio WAV for Whisper transcription."""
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
