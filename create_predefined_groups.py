from PIL import Image
import os
from math import cos, sin, pi

def get_image_files(directory):
    """Get all PNG image files from the directory."""
    return [f for f in os.listdir(directory) if f.endswith('.png') and f != 'bg.png']

def resize_maintaining_aspect_ratio(image, target_width):
    """Resize image maintaining aspect ratio based on target width."""
    w_percent = target_width / float(image.size[0])
    target_height = int(float(image.size[1]) * float(w_percent))
    return image.resize((target_width, target_height), Image.LANCZOS)

def get_circle_positions(radius, center):
    """Get positions evenly distributed around a circle with one in center."""
    positions = []
    center_x, center_y = center
    
    # Add center position first
    positions.append((center_x, center_y))
    
    # Calculate positions for 5 images around the circle
    start_angle = -pi/2  # Start from top (-90 degrees)
    angle_step = 2 * pi / 5  # Divide circle into 5 equal parts
    
    for i in range(5):
        angle = start_angle + (i * angle_step)
        x = center_x + radius * cos(angle)
        y = center_y + radius * sin(angle)
        positions.append((int(x), int(y)))
    
    return positions

def create_combined_image(background_path, image_paths, output_path):
    """Create a combined image with background and 6 overlaid images."""
    # Open the background image
    background = Image.open(background_path)
    bg_width, bg_height = background.size
    
    # Calculate circle parameters
    center = (bg_width // 2, bg_height // 2)
    radius = min(bg_width, bg_height) * 0.35  # Use 35% of the smaller dimension for radius
    
    # Get positions around the circle and center
    positions = get_circle_positions(radius, center)
    
    # Create a copy of the background
    result = background.copy()
    
    # Use fixed width of 700 pixels for all images
    target_width = 800  # Fixed width for all images
    
    # Place each image
    for img_path, pos in zip(image_paths, positions):
        if img_path is not None and os.path.exists(img_path):
            # Open and resize the overlay image maintaining aspect ratio
            overlay = Image.open(img_path)
            overlay = resize_maintaining_aspect_ratio(overlay, target_width)
            
            # Calculate position to center the overlay at the specified position
            x = pos[0] - overlay.size[0]//2
            y = pos[1] - overlay.size[1]//2
            
            # Ensure the overlay has an alpha channel
            if overlay.mode != 'RGBA':
                overlay = overlay.convert('RGBA')
            
            # Paste the overlay onto the result
            result.paste(overlay, (x, y), overlay)
    
    # Save the result
    result.save(output_path)

def get_predefined_groups():
    """Return the predefined groups of images."""
    groups = [
        ["image2", "image7", "image12", "image17", "image22", "image27"],
        ["image7", "image1", "image8", "image9", "image11", "image10"],
        ["image6", "image16", "image7", "image28", "image24", "image20"],
        ["image4", "image14", "image21", "image7", "image30", "image23"],
        ["image5", "image29", "image26", "image15", "image7", "image18"],
        ["image3", "image13", "image19", "image25", "image31", "image7"],
        ["image1", "image2", "image3", "image4", "image5", "image6"],
        ["image11", "image21", "image2", "image16", "image26", "image31"],
        ["image9", "image24", "image14", "image2", "image19", "image29"],
        ["image10", "image20", "image25", "image30", "image2", "image15"],
        ["image8", "image18", "image13", "image23", "image28", "image2"],
        ["image27", "image28", "image31", "image1", "image29", "image30"],
        ["image15", "image6", "image27", "image11", "image23", "image19"],
        ["image16", "image4", "image9", "image18", "image27", "image25"],
        ["image13", "image5", "image10", "image27", "image21", "image24"],
        ["image14", "image27", "image20", "image3", "image8", "image26"],
        ["image17", "image19", "image18", "image20", "image1", "image21"],
        ["image25", "image11", "image17", "image5", "image14", "image28"],
        ["image26", "image17", "image30", "image6", "image9", "image13"],
        ["image23", "image10", "image16", "image29", "image3", "image17"],
        ["image24", "image8", "image15", "image31", "image17", "image4"],
        ["image22", "image23", "image24", "image26", "image25", "image1"],
        ["image20", "image22", "image29", "image13", "image4", "image11"],
        ["image21", "image3", "image28", "image22", "image15", "image9"],
        ["image18", "image31", "image22", "image10", "image6", "image14"],
        ["image19", "image30", "image5", "image8", "image16", "image22"],
        ["image12", "image15", "image1", "image14", "image13", "image16"],
        ["image30", "image12", "image11", "image24", "image18", "image3"],
        ["image31", "image9", "image23", "image12", "image20", "image5"],
        ["image28", "image26", "image4", "image19", "image10", "image12"],
        ["image29", "image25", "image6", "image21", "image12", "image8"]
    ]
    return groups

def map_image_numbers_to_files(image_files):
    """Map image numbers to actual filenames."""
    # Sort image files to ensure consistent mapping
    sorted_files = sorted(image_files)
    
    # Create mapping from imageX to actual filename
    mapping = {}
    for i, filename in enumerate(sorted_files, 1):
        mapping[f"image{i}"] = filename
    
    return mapping

def main():
    # Define paths
    current_dir = os.path.dirname(os.path.abspath(__file__))
    images_dir = os.path.join(current_dir, 'images')
    bg_path = os.path.join(current_dir, 'bg.png')
    output_dir = os.path.join(current_dir, 'output')
    
    # Create output directory if it doesn't exist
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Get all image files and create mapping
    image_files = get_image_files(images_dir)
    image_mapping = map_image_numbers_to_files(image_files)
    
    # Get predefined groups
    groups = get_predefined_groups()
    
    print(f"Creating {len(groups)} images with predefined groups...")
    
    # Create images for each group
    for i, group in enumerate(groups):
        # Map image numbers to actual filenames
        image_paths = [os.path.join(images_dir, image_mapping[img]) for img in group]
        
        # Create output path
        output_path = os.path.join(output_dir, f'combined_{i+1}.png')
        
        # Create the combined image
        create_combined_image(bg_path, image_paths, output_path)
        print(f'Created combined image {i+1} of {len(groups)}')

if __name__ == "__main__":
    main() 