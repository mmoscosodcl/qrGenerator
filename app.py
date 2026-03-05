import qrcode
from qrcode.constants import ERROR_CORRECT_H
from PIL import Image, ImageDraw, ImageFont
import sys
import textwrap

# Get the URL from command-line arguments
if len(sys.argv) < 3:
    print("Usage: python app.py <URL> <ProjectName> [OutputFile]")
    sys.exit(1)

url = sys.argv[1]
project_name = sys.argv[2]
output_file = sys.argv[3] if len(sys.argv) > 3 else "custom_qrcode_with_signature.png"

# Create a QRCode object with custom parameters
qr = qrcode.QRCode(
    version=1,  # Controls the size of the QR code (1-40)
    error_correction=ERROR_CORRECT_H,  # Error correction level (L, M, Q, H)
    box_size=10,  # Number of pixels for each "box"
    border=4,  # Thickness of the border in "boxes"
)

# Add data to the QR code
qr.add_data(url)
qr.make(fit=True)

# Create an image from the QR code with custom colors
img = qr.make_image(fill_color="black", back_color="white").convert("RGB")  # Ensure RGB mode

# Add a signature below the QR code

signature_lines = ["Dirección de Tecnologías Educativas"]
# Wrap the project name if it exceeds 35 characters
project_lines = textwrap.wrap(f"Proyecto: {project_name}", width=35)
signature_lines.extend(project_lines)

font_path = "/Library/Fonts/Arial.ttf"  # Adjust the path to a valid font file
font_size = 20

try:
    font = ImageFont.truetype(font_path, font_size)
except IOError:
    print("Font file not found. Please check the font path.")
    sys.exit(1)

# Calculate the size needed for all lines
qr_width, qr_height = img.size
line_heights = []
max_text_width = 0
for line in signature_lines:
    bbox = font.getbbox(line)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    line_heights.append(text_height)
    if text_width > max_text_width:
        max_text_width = text_width

# Determine final width: Max of QR width, Text Width + Padding, or Suggested Minimum
min_suggested_width = 420
final_width = max(qr_width, max_text_width + 40, min_suggested_width)

total_text_height = sum(line_heights) + (len(signature_lines) - 1) * 4  # 4px between lines
new_height = qr_height + total_text_height + 20  # 20px padding bottom

# Create a new image with extra space for the signature
new_img = Image.new("RGB", (final_width, new_height), "white")

# Center the QR code
qr_x_pos = (final_width - qr_width) // 2
new_img.paste(img, (qr_x_pos, 0))

# Draw each line of the signature
draw = ImageDraw.Draw(new_img)
current_y = qr_height + 5  # 5px padding below QR
for i, line in enumerate(signature_lines):
    bbox = font.getbbox(line)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    text_x = (final_width - text_width) // 2
    draw.text((text_x, current_y), line, font=font, fill="black")
    current_y += text_height + 4  # 4px between lines

# Save the image
new_img.save(output_file)