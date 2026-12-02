from functools import lru_cache
from PIL import Image


@lru_cache(maxsize=1)
def load_caption_model():
    """Load BLIP once; the first call downloads model weights if not cached."""
    from transformers import pipeline

    return pipeline(
        task="image-to-text",
        model="Salesforce/blip-image-captioning-base",
        device=-1,
    )


def describe_image(image, captioner=None) -> str:
    """Generate a natural-language caption for an RGB frame."""
    model = captioner or load_caption_model()
    pil_image = image if isinstance(image, Image.Image) else Image.fromarray(image)
    output = model(pil_image)
    if not output:
        return "No description generated."
    return output[0].get("generated_text", "No description generated.")
