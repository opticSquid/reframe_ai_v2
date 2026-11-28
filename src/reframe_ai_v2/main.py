from reframe_ai_v2.helpers import extract_audio, extract_low_fps_video_chunks
import structlog


def main():
    if __name__ == "__main__":
        structlog.configure(
            processors=[
                structlog.contextvars.merge_contextvars,
                structlog.processors.add_log_level,
                structlog.processors.TimeStamper(fmt="iso"),
                # structlog.processors.JSONRenderer(),
                structlog.dev.ConsoleRenderer(),
            ]
        )

        log = structlog.get_logger()

        with open("./src/reframe_ai_v2/resources/banner.txt", "r") as f:
            print(f.read())

        log.info("Reframe AI v2 is running...")

        input_video = "/home/soumalya/Development/reframe_ai_v2/data/videos/video2.mp4"
        structlog.contextvars.bind_contextvars(input_video=input_video)
        log.info("phase 1 is starting...")
        output_audio_dir = "/home/soumalya/Development/reframe_ai_v2/output/audio"
        output_video_dir = "/home/soumalya/Development/reframe_ai_v2/output/video"

        log.debug("starting audio extraction")
        extract_audio(input_video, output_audio_dir, log)

        log.debug("starting video chunk extraction")
        extract_low_fps_video_chunks(input_video, output_video_dir, log)


main()
