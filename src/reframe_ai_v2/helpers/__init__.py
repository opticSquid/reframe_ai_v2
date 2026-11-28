from .ffmpeg import _extract_audio, _generate_low_res_low_fps_proxy

__all__ = ["extract_audio", "generate_low_res_low_fps_proxy"]

extract_audio = _extract_audio
generate_low_res_low_fps_proxy = _generate_low_res_low_fps_proxy
