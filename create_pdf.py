from PIL import Image
import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
import glob

def create_pdf_with_images(input_dir, output_pdf):
    """Create a PDF with 2 images per A4 page, arranged vertically."""
    # A4 size in points (width, height)
    page_width, page_height = A4
    
    # Calculate image size and positions
    # Use 80% of page width for each image
    image_width = page_width * 0.8
    # Use 42% of page height for each image (leaving space for margins)
    image_height = page_height * 0.42
    
    # Calculate margins and positions
    left_margin = (page_width - image_width) / 2
    # Divide remaining vertical space into three parts for top, middle, and bottom margins
    vertical_spacing = (page_height - (image_height * 2)) / 3
    
    # Get all combined images
    image_files = sorted(glob.glob(os.path.join(input_dir, 'combined_*.png')))
    
    # Create PDF
    c = canvas.Canvas(output_pdf, pagesize=A4)
    
    # Process images two at a time
    for i in range(0, len(image_files), 2):
        # First (top) image on the page
        img1_path = image_files[i]
        img1 = Image.open(img1_path)
        # Resize image maintaining aspect ratio
        img1_aspect = img1.size[0] / img1.size[1]
        if img1_aspect > (image_width / image_height):
            # Width limited
            new_width = image_width
            new_height = new_width / img1_aspect
        else:
            # Height limited
            new_height = image_height
            new_width = new_height * img1_aspect
        
        # Calculate centering offsets for top image
        x_offset1 = (image_width - new_width) / 2
        y_offset1 = (image_height - new_height) / 2
        
        # Draw first (top) image
        top_image_y = page_height - vertical_spacing - image_height
        c.drawImage(ImageReader(img1_path),
                   left_margin + x_offset1,
                   top_image_y + y_offset1,
                   width=new_width,
                   height=new_height)
        
        # If there's a second image for this page
        if i + 1 < len(image_files):
            img2_path = image_files[i + 1]
            img2 = Image.open(img2_path)
            # Resize image maintaining aspect ratio
            img2_aspect = img2.size[0] / img2.size[1]
            if img2_aspect > (image_width / image_height):
                # Width limited
                new_width = image_width
                new_height = new_width / img2_aspect
            else:
                # Height limited
                new_height = image_height
                new_width = new_height * img2_aspect
            
            # Calculate centering offsets for bottom image
            x_offset2 = (image_width - new_width) / 2
            y_offset2 = (image_height - new_height) / 2
            
            # Draw second (bottom) image
            bottom_image_y = vertical_spacing
            c.drawImage(ImageReader(img2_path),
                       left_margin + x_offset2,
                       bottom_image_y + y_offset2,
                       width=new_width,
                       height=new_height)
        
        # Add page number at the bottom
        page_num = (i // 2) + 1
        c.setFont("Helvetica", 12)
        c.drawString(page_width/2 - 20, 15, f"Page {page_num}")
        
        c.showPage()
    
    c.save()

def main():
    # Define paths
    current_dir = os.path.dirname(os.path.abspath(__file__))
    input_dir = os.path.join(current_dir, 'output')
    output_pdf = os.path.join(current_dir, 'combined_images.pdf')
    
    print("Creating PDF with 2 images per page...")
    create_pdf_with_images(input_dir, output_pdf)
    print(f"PDF created successfully: {output_pdf}")

if __name__ == "__main__":
    main() 