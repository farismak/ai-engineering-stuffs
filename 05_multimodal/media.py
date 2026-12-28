import base64
from io import BytesIO

from PIL import Image


# 10. Read the final answer aloud and return MP3 bytes to Gradio.
def talker(client, reply):
    audio_response = client.chat.completions.create(
        model="gpt-audio-1.5",
        modalities=["text", "audio"],
        audio={"voice": "onyx", "format": "mp3"},
        messages=[
            {"role": "system", "content": "Read the text aloud exactly as written. Do not answer it."},
            {"role": "user", "content": reply}
        ]
    )
    audio_base64 = audio_response.choices[0].message.audio.data
    return base64.b64decode(audio_base64)


# 11. Generate one destination image and open it directly in memory.
def artist(client, city):
    image_response = client.images.generate(
        model="gpt-image-2.6-flare",
        prompt=f"A vibrant pop-art travel poster of {city}, featuring its landmarks.",
        size="1024x1024",
        quality="low",
        n=1
    )
    image_base64 = image_response.data[0].b64_json
    image_bytes = base64.b64decode(image_base64)
    return Image.open(BytesIO(image_bytes))
