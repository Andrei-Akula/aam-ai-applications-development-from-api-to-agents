import base64
import json
from datetime import datetime

import requests

from commons.constants import OPENAI_API_KEY, OPENAI_HOST


# https://developers.openai.com/api/docs/guides/audio#add-audio-to-your-existing-application

#TODO:
# You need to generate answer in audio format based on the audio message:
#   - Create Client that is similar with OpenAIClients but extracts from message audio (instead of content)
#   - Call API
#   - Get response as base64 content, decode and save as .mp3 file
# ---
# Hints:
#   - Use /v1/chat/completions endpoint
#   - Use gpt-4o-audio-preview model
#   - Use modalities=["text", "audio"]
#   - Use audio={"voice": "ballad", "format": "mp3"}
#   - Use similar method to encode audio as you have done for images encoding


def main(**kwargs):
    url = OPENAI_HOST + "/v1/chat/completions"
    headers={ 
        "Authorization": "Bearer " + OPENAI_API_KEY,
        "Content-Type": "application/json"
    }

    json.dumps(kwargs, indent=2)

    response = requests.post(
        url=url,
        headers=headers,
        json=kwargs
    )

    if response.status_code == 200:
        data = response.json()
        # json.dumps(data, indent=2)
        audio_data = data.get("choices", [{}])[0].get("message", {}).get("audio", {}).get("data")
        if audio_data:
            audio_bytes = base64.b64decode(audio_data)
            output_file = f"sts - {datetime.now()}.mp3"

            with open(output_file, 'wb') as f:
                f.write(audio_bytes)
    else:
        raise Exception(f"HTTP {response.status_code}: {response.text}") 

def encode_audio(audio_file_path):
    with open(audio_file_path, "rb") as audio_file:
        return base64.b64encode(audio_file.read()).decode("utf-8")

main(
    model="gpt-audio",
    modalities=["text", "audio"],
    audio={"voice": "ballad", "format": "mp3"},
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "input_audio",
                    "input_audio": {
                        "data": encode_audio("t3_content_generation/t5/question.mp3"),
                        "format": "mp3"
                    }
                }
            ]
        }
    ]
)