import json

import requests

from commons.constants import OPENAI_API_KEY, OPENAI_HOST


# https://developers.openai.com/api/docs/guides/speech-to-text

#TODO:
# You need to transcribe 'audio_sample.mp3':
#   - Create Client that will go to transcriptions OpenAI API
#   - Call API and provide file (pay attention that you work with 'multipart/form-data')
#   - Get response with transcription
# ---
# Hints:
#   - Use /v1/audio/transcriptions endpoint
#   - Use whisper-1 or gpt-4o-transcribe model


def main(file_path, **kwargs):
    url = OPENAI_HOST + "/v1/audio/transcriptions"
    headers = { "Authorization": "Bearer " + OPENAI_API_KEY }

    with open(file_path, "rb") as file:
        files = { "file": file }

        response = requests.post(
            url=url,
            headers=headers,
            files=files,
            data=kwargs
        )

        if response.status_code == 200:
            data = response.json()
            print(json.dumps(data, indent=2))
        else:
            raise Exception(f"HTTP {response.status_code}: {response.text}")


main(
    "t3_content_generation/t3/audio_sample.mp3",
    model="gpt-4o-transcribe"
)