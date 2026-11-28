from reframe_ai_v2.stages import stage1response
import structlog
from pathlib import Path
from transformers import AutoProcessor, AutoModelForImageTextToText
from typing import Any, Literal, TypedDict


class _videocontent(TypedDict):
    type: Literal["video"]
    url: str


class _textcontent(TypedDict):
    type: Literal["text"]
    text: str


class _message(TypedDict):
    role: Literal["user", "assistant", "system"]
    content: list[_videocontent | _textcontent]


class _visualunderstanding(TypedDict):
    video_chunk: str
    understanding: str


def _check_dir_is_empty(dir_path: str) -> bool:
    """Checks if a directory is empty at the given path."""
    dirpath = Path(dir_path)
    if dirpath.is_dir() and not any(dirpath.iterdir()):
        return True
    return False


def _visually_understand(messages: list[_message], log: Any) -> str:
    """run VLM model on a given video chunk"""
    log.debug("running vlm model on video chunk")
    MODEL_ID = "openbmb/MiniCPM-V-4.6"
    processor = AutoProcessor.from_pretrained(MODEL_ID)
    model = AutoModelForImageTextToText.from_pretrained(
        MODEL_ID,
        torch_dtype="auto",
        attn_implementation="flash_attention_2",
        device_map="auto",
    )
    downsample_mode = "16x"
    inputs = processor.apply_chat_template(
        messages,
        tokenize=True,
        add_generation_prompt=True,
        return_dict=True,
        return_tensors="pt",
        downsample_mode=downsample_mode,
        max_num_frames=128,
        stack_frames=1,
        max_slice_nums=1,
        use_image_id=False,
    ).to(model.device)
    generated_ids = model.generate(
        **inputs, downsample_mode=downsample_mode, max_new_tokens=2048
    )

    generated_ids_trimmed = [
        out_ids[len(in_ids) :]
        for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
    ]
    output_text = processor.batch_decode(
        generated_ids_trimmed,
        skip_special_tokens=True,
        clean_up_tokenization_spaces=False,
    )
    log.debug(f"video understanding: {output_text}")
    return str(output_text[0])


def _stage21(video_chunk_dir: str, log: Any) -> list[_visualunderstanding]:
    """iterates over each chunk and understands the scene visually"""
    messages: list[_message] = [
        {
            "role": "user",
            "content": [
                {"type": "video", "url": ""},
                {
                    "type": "text",
                    "text": "Describe this video in detail. Follow the timeline and focus on on-screen text, interface changes, main actions, and scene changes.",
                },
            ],
        },
    ]
    chunk_dir = Path(video_chunk_dir)
    understandings: list[_visualunderstanding] = []
    for chunk in chunk_dir.iterdir():
        structlog.contextvars.bind_contextvars(video_chunk=chunk)
        messages[0]["content"][0] = {"type": "video", "url": str(chunk)}
        understanding = _visually_understand(messages, log)
        understandings.append(
            _visualunderstanding(video_chunk=str(chunk), understanding=understanding)
        )
    return understandings


def _stage2(stage1res: stage1response, log: Any) -> None:
    """runs vlm model via transformers library to understand chunks"""
    log.info("stage2 2 starting...")
    if _check_dir_is_empty(stage1res["video_ouput_dir"]):
        raise FileNotFoundError(
            f"video chunks not found in given path: {stage1res['video_ouput_dir']}"
        )
    visual_understanding = _stage21(stage1res["video_ouput_dir"], log)
