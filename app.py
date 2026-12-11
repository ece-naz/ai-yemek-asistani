import os
from yemek_tarifi import CUSTOM_CSS, ORGANIC_THEME, demo

if __name__ == "__main__":
    if os.getenv("SPACE_ID"):
        demo.launch(theme=ORGANIC_THEME, css=CUSTOM_CSS)
    else:
        demo.launch(share=True, inbrowser=True, theme=ORGANIC_THEME, css=CUSTOM_CSS)
