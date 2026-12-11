import os
from yemek_tarifi import CUSTOM_CSS, ORGANIC_THEME, demo

if __name__ == "__main__":
    port = os.getenv("PORT")
    if port or os.getenv("RENDER") or os.getenv("SPACE_ID"):
        demo.launch(
            server_name="0.0.0.0",
            server_port=int(port or 7860),
            theme=ORGANIC_THEME,
            css=CUSTOM_CSS,
        )
    else:
        demo.launch(share=True, inbrowser=True, theme=ORGANIC_THEME, css=CUSTOM_CSS)
