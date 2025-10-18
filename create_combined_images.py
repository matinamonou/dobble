from PIL import Image
import os
from math import ceil, cos, sin, pi

def get_image_files(directory):
    """Get all PNG image files from the directory."""
    return [f for f in os.listdir(directory) if f.endswith('.png') and f != 'bg.png']

def resize_maintaining_aspect_ratio(image, target_width):
    """Resize image maintaining aspect ratio based on target width."""
    w_percent = target_width / float(image.size[0])
    target_height = int(float(image.size[1]) * float(w_percent))
    return image.resize((target_width, target_height), Image.Resampling.LANCZOS)

def get_circle_positions(num_positions, radius, center):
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
    positions = get_circle_positions(6, radius, center)
    
    # Create a copy of the background
    result = background.copy()
    
    # Calculate the target width for overlaid images (30% of background width)
    target_width = int(bg_width * 0.3)
    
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

def main():
    # Define paths
    current_dir = os.path.dirname(os.path.abspath(__file__))
    images_dir = os.path.join(current_dir, 'images')
    bg_path = os.path.join(current_dir, 'bg.png')
    output_dir = os.path.join(current_dir, 'output')
    
    # Create output directory if it doesn't exist
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Get all image files
    image_files = get_image_files(images_dir)
    total_images = len(image_files)
    
    # Calculate number of output images needed
    num_output_images = ceil(total_images / 6)
    
    # Process images in groups of 6
    for i in range(num_output_images):
        start_idx = i * 6
        end_idx = min(start_idx + 6, total_images)
        current_group = image_files[start_idx:end_idx]
        
        # Pad with None if we don't have 6 images
        while len(current_group) < 6:
            current_group.append(None)
        
        # Create full paths for images
        image_paths = [os.path.join(images_dir, img) if img else None for img in current_group]
        
        # Create output path
        output_path = os.path.join(output_dir, f'combined_{i+1}.png')
        
        # Create the combined image
        create_combined_image(bg_path, image_paths, output_path)
        print(f'Created combined image {i+1} of {num_output_images}')

if __name__ == "__main__":
    main() 