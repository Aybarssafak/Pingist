from PIL import Image, ImageDraw, ImageFont
import os

def create_icon():
    # Create directory if not exists
    if not os.path.exists("assets"):
        os.makedirs("assets")

    # Define size and colors
    size = (256, 256)
    bg_color = (20, 20, 30) # Dark blue-ish
    fg_color = (44, 201, 133) # Valorant Green-ish #2CC985
    
    # Create image
    img = Image.new('RGBA', size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Draw rounded rectangle background
    draw.rounded_rectangle([(10, 10), (246, 246)], radius=60, fill=bg_color, outline=fg_color, width=10)

    # Draw Text "P"
    # Try to load a font, fallback to default
    try:
        font = ImageFont.truetype("arial.ttf", 160)
    except:
        font = ImageFont.load_default()

    # Calculate text position (centering)
    text = "P"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    x = (size[0] - text_width) / 2
    y = (size[1] - text_height) / 2 - 20 # Adjust slightly up

    draw.text((x, y), text, font=font, fill=fg_color)

    # Save as ICO
    img.save("assets/icon.ico", format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    print("Icon created at assets/icon.ico")

if __name__ == "__main__":
    create_icon()
