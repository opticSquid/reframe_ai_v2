from typing import Any


class VideoChunksExistsError(FileExistsError):
    def __init__(self, message: Any, chunk_dir: str):
        super.__init__(message)
        self.message = message
        self.chunk_dir = chunk_dir


class AudioFileExistsError(FileExistsError):
    def __init__(self, message: Any, output_dir: str):
        super.__init__(message)
        self.message = message
        self.output_dir = output_dir
