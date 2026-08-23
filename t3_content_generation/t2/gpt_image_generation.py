import base64
from datetime import datetime

from commons.constants import OPENAI_HOST
from t3_content_generation._openai_client import OpenAIClientT3


# https://developers.openai.com/api/reference/resources/images/methods/generate
# ---
# Request:
# curl -X POST "https://api.openai.com/v1/images/generations" \
#     -H "Authorization: Bearer $OPENAI_API_KEY" \
#     -H "Content-type: application/json" \
#     -d '{
#         "model": "gpt-image-2",
#         "prompt": "smiling catdog."
#     }'
# Response:
# {
#   "created": 1699900000,
#   "data": [
#     {
#       "b64_json": Qt0n6ArYAEABGOhEoYgVAJFdt8jM79uW2DO...,
#     }
#   ]
# }

#TODO:
# You need to create some images with `gpt-image-2` model:
#   - Generate an image with 'Smiling catdog'
#   - Decode and save it locally
# ---
# Hints:
#   - Use OpenAIClientT3 to connect to OpenAI API
#   - Use /v1/images/generations endpoint
#   - The image will be returned in base64 format


def main(model_name: str, request: str, **kwargs):
    # Initialize the OpenAI client
    client = OpenAIClientT3(
        endpoint=f"{OPENAI_HOST}/v1/images/generations"
    )

    data = client.call(
        model=model_name,
        prompt=request,
        **kwargs
    )

    image_b64 = data.get("data", [{}])[0].get("b64_json", "")
    if image_b64:
        image_bytes = base64.b64decode(image_b64)
        filename = f"{request.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        with open(filename, "wb") as f:
            f.write(image_bytes)
        print(f"Image saved as {filename}")
    else:
        print("No image data received.")

main(model_name="gpt-image-2", request="smiling catdog")