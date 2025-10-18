from PIL import Image
import os
from math import ceil, cos, sin, pi
import random
from itertools import combinations

def get_image_files(directory):
    """Get all PNG image files from the directory."""
    return [f for f in os.listdir(directory) if f.endswith('.png') and f != 'bg.png']

def resize_maintaining_aspect_ratio(image, target_width):
    """Resize image maintaining aspect ratio based on target width."""
    w_percent = target_width / float(image.size[0])
    target_height = int(float(image.size[1]) * float(w_percent))
    return image.resize((target_width, target_height), Image.Resampling.LANCZOS)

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

def check_valid_combination(new_group, existing_groups):
    """Check if a new group satisfies our conditions with existing groups."""
    if not existing_groups:
        return True
    
    for group in existing_groups:
        # Check number of shared images
        shared = set(new_group) & set(group)
        if len(shared) != 1:
            return False
        
        # Check if shared image is in same position
        shared_img = list(shared)[0]
        if new_group.index(shared_img) == group.index(shared_img):
            return False
    
    return True

def generate_balanced_combinations(images, num_groups=31):
    """Generate groups where each pair shares exactly one image in different positions."""
    if len(images) < 31:
        raise ValueError("Need at least 31 images")
    
    all_groups = []
    
    # We'll use a systematic approach:
    # 1. Each image will be the "anchor" for 6 groups (one in each position)
    # 2. For each anchor image, we'll create groups where it appears in different positions
    
    for anchor_idx in range(6):  # Use first 6 images as anchors
        anchor_img = images[anchor_idx]
        remaining_images = [img for img in images if img != anchor_img]
        
        # Create 5 groups with this anchor image
        for pos in range(6):
            if len(all_groups) >= num_groups:
                break
                
            # Create a new group
            group = [None] * 6
            group[pos] = anchor_img  # Place anchor image at current position
            
            # Fill other positions with unused images
            used_images = set()
            used_images.add(anchor_img)
            
            for i in range(6):
                if i != pos:  # Skip the position where anchor image is
                    # Find an image that works
                    for img in remaining_images:
                        if img not in used_images:
                            can_use = True
                            # Check if this image works with all existing groups
                            for existing_group in all_groups:
                                shared = set(existing_group) & (set(group) | {img})
                                if len(shared) > 1:
                                    can_use = False
                                    break
                            
                            if can_use:
                                group[i] = img
                                used_images.add(img)
                                break
            
            # If we successfully filled all positions
            if None not in group:
                all_groups.append(group)
                print(f"Found group {len(all_groups)} of {num_groups}")
    
    # If we need more groups, create them with remaining images
    while len(all_groups) < num_groups:
        # Take unused images
        used = set(img for group in all_groups for img in group)
        unused = [img for img in images if img not in used]
        
        if not unused:
            unused = images  # If all images are used, start over
        
        # Create a new group
        group = unused[:6]
        if check_valid_combination(group, all_groups):
            all_groups.append(group)
            print(f"Found group {len(all_groups)} of {num_groups}")
    
    if len(all_groups) < num_groups:
        raise ValueError(f"Could only generate {len(all_groups)} valid groups")
    
    return all_groups[:num_groups]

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
    
    print(f"Generating balanced combinations for {total_images} images...")
    
    try:
        # Generate the balanced combinations
        groups = generate_balanced_combinations(image_files)
        
        print("\nCreating images from the combinations...")
        
        # Create images for each combination
        for i, group in enumerate(groups):
            # Create full paths for images
            image_paths = [os.path.join(images_dir, img) for img in group]
            
            # Create output path
            output_path = os.path.join(output_dir, f'combined_{i+1}.png')
            
            # Create the combined image
            create_combined_image(bg_path, image_paths, output_path)
            print(f'Created combined image {i+1} of {len(groups)}')
            
    except ValueError as e:
        print(f"Error: {e}")
        return

if __name__ == "__main__":
    main() 