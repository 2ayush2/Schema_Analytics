import streamlit as st
import requests
from PIL import Image, ImageDraw
from io import BytesIO
import base64
import ast
from config.settings import settings

FASTAPI_URL = f"{settings.FASTAPI_BASE_URL}/chat"

st.title("ShowUI-2B Chat App with Visualization")

# --- Session state ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Draw click on PIL image ---
def draw_click_on_pil(img: Image.Image, click_xy, radius=25):
    x, y = click_xy
    x_px, y_px = x * img.width, y * img.height
    draw = ImageDraw.Draw(img)
    draw.ellipse(
        (x_px - radius, y_px - radius, x_px + radius, y_px + radius),
        fill="red",
    )
    return img

# --- Convert uploaded file or URL to PIL image ---
def load_image(image_input):
    if isinstance(image_input, str):
        if image_input.startswith("http"):
            img = Image.open(BytesIO(requests.get(image_input).content)).convert("RGB")
        elif image_input.startswith("data:image"):
            header, b64data = image_input.split(",", 1)
            img = Image.open(BytesIO(base64.b64decode(b64data))).convert("RGB")
        else:
            img = Image.open(image_input).convert("RGB")
    else:
        img = Image.open(image_input).convert("RGB")
    return img

# --- Display chat history ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "image" in message and message["image"]:
            st.image(message["image"], use_container_width=True)

# --- User input ---
prompt = st.chat_input("Enter your prompt...")

# --- Image input ---
image_option = st.radio("Image Input:", ("URL", "Upload"))
image_input = None
uploaded_image_name = None

if image_option == "URL":
    url_input = st.text_input("Image URL:")
    if url_input:
        image_input = url_input
elif image_option == "Upload":
    uploaded_file = st.file_uploader("Upload Image", type=["png", "jpg", "jpeg"])
    if uploaded_file:
        image_input = uploaded_file
        uploaded_image_name = uploaded_file.name

# --- When user submits ---
if prompt and image_input:
    pil_image = load_image(image_input)

    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
        st.image(pil_image, caption="Original Image", use_container_width=True)

    st.session_state.messages.append({
        "role": "user",
        "content": prompt,
        "image": pil_image
    })

    # Send image to FastAPI
    # Convert to base64 to send
    buffered = BytesIO()
    pil_image.save(buffered, format="PNG")
    image_base64 = f"data:image/png;base64,{base64.b64encode(buffered.getvalue()).decode()}"

    with st.spinner("Generating response..."):
        try:
            response = requests.post(
                FASTAPI_URL,
                json={"prompt": prompt, "image_data": image_base64}
            )
            response.raise_for_status()
            data = response.json()

            if data.get("error"):
                st.error(f"Error: {data.get('error')}")
                result_text = data.get("error")
                clicked_image = pil_image
            else:
                result = data.get("response")
                result_text = str(result)

                # If coordinates returned, draw on original PIL image
                if isinstance(result, list) and len(result) == 2:
                    clicked_image = draw_click_on_pil(pil_image.copy(), result, radius=15)
                else:
                    clicked_image = pil_image

        except Exception as e:
            st.error(f"Error: {str(e)}")
            result_text = "Sorry, an error occurred."
            clicked_image = pil_image

    # Display assistant response
    with st.chat_message("assistant"):
        st.markdown(result_text)
        st.image(clicked_image, caption="Predicted Click Location", use_container_width=True)

    st.session_state.messages.append({
        "role": "assistant",
        "content": result_text,
        "image": clicked_image
    })
