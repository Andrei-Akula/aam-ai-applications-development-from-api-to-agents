import json
from datetime import datetime

import requests

from commons.constants import OPENAI_API_KEY, OPENAI_HOST


class Voice:
    alloy: str = 'alloy'
    ash: str = 'ash'
    ballad: str = 'ballad'
    coral: str = 'coral'
    echo: str = 'echo'
    fable: str = 'fable'
    nova: str = 'nova'
    onyx: str = 'onyx'
    sage: str = 'sage'
    shimmer: str = 'shimmer'


# https://developers.openai.com/api/docs/guides/text-to-speech
# Request:
# curl https://api.openai.com/v1/audio/speech \
#   -H "Authorization: Bearer $OPENAI_API_KEY" \
#   -H "Content-Type: application/json" \
#   -d '{
#     "model": "gpt-4o-mini-tts",
#     "input": "Why can't we say that black is white?",
#     "voice": "coral",
#     "instructions": "Speak in a cheerful and positive tone."
#   }' \
# Response:
#   bytes with audio

#TODO:
# You need to convert text to speech:
#   - Create Client that will go to speech OpenAI API
#   - Call API
#   - Get response and save as .mp3 file
# ---
# Hints:
#   - Use /v1/audio/speech endpoint
#   - Use gpt-4o-mini-tts model


def main():
    url=OPENAI_HOST + "/v1/audio/speech"
    headers={ 
        "Authorization": "Bearer " + OPENAI_API_KEY,
         "Content-Type": "application/json"
    }

    data = {
        "model": "gpt-4o-mini-tts",
        "input": "Why can't we say that black is white?",
        "voice": "coral",
        "instructions": "Speak in a cheerful and positive tone."
    }

    print(json.dumps(data, indent=2))

    response = requests.post(
        url=url,
        headers=headers,
        json=data
    )

    if response.status_code == 200:
        file_name = f"tts-{datetime.now()}.mp3"
        with open(file_name, "wb") as f:
            f.write(response.content)
            print(f"Audio saved to {file_name}")
    else:
        raise Exception(f"HTTP {response.status_code}: {response.text}") 

main()