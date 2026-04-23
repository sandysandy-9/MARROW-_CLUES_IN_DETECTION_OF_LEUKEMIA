from PIL import Image, ImageDraw, ImageFont
import os

def create_reference_images():
    output_dir = "static/reference"
    os.makedirs(output_dir, exist_ok=True)
    
    classes = {
        "Benign": (100, 200, 100), # Greenish
        "Pre": (255, 165, 0),      # Orange
        "Pro": (255, 69, 0),       # Red-Orange
        "Early": (255, 215, 0)     # Gold
    }
    
    for class_name, color in classes.items():
        # Create a 300x300 image
        img = Image.new('RGB', (300, 300), color=(240, 240, 240))
        draw = ImageDraw.Draw(img)
        
        # Draw a "Cell" circle
        draw.ellipse((50, 50, 250, 250), fill=color, outline=(0,0,0))
        
        # Draw Text
        # Load default font
        try:
            # Try to load a nicer font, fallback to default
            font = ImageFont.truetype("arial.ttf", 24)
        except IOError:
            font = ImageFont.load_default()
            
        text = f"Reference:\n{class_name}"
        
        # approximate centering logic
        draw.text((100, 130), text, fill=(0,0,0), font=font)
        
        filename = f"reference_{class_name.lower()}.png"
        filepath = os.path.join(output_dir, filename)
        img.save(filepath)
        print(f"Created {filepath}")

if __name__ == "__main__":
    create_reference_images()
