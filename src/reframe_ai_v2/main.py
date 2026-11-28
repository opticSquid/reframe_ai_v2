from reframe_ai_v2.stages import stage1, stage2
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

        res = stage1(
            input_video,
            "/home/soumalya/Development/reframe_ai_v2/output/audio",
            "/home/soumalya/Development/reframe_ai_v2/output/video",
            log,
        )

        stage2(res, log)

        log.info("Reframe AI v2 has completed its tasks.")


main()
