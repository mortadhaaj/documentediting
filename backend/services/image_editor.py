from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np
import os

class ImageEditor:
    """Edits images directly - no coordinate conversion needed!"""

    def __init__(self):
        # Try to find system fonts for better text rendering
        self.font_paths = {
            'Arial': self._find_font('Arial'),
            'Helvetica': self._find_font('Arial'),  # Use Arial as Helvetica substitute
            'Times New Roman': self._find_font('Times New Roman'),
            'Courier': self._find_font('Courier New'),
            'Courier New': self._find_font('Courier New'),
        }

    def _find_font(self, font_name):
        """Try to find a system font"""
        possible_paths = [
            f"/usr/share/fonts/truetype/liberation/{font_name.lower().replace(' ', '-')}.ttf",
            f"/usr/share/fonts/truetype/dejavu/DejaVu{font_name.replace(' ', '')}.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",  # Fallback
        ]

        for path in possible_paths:
            if os.path.exists(path):
                return path

        # Return None to use default font
        return None

    def apply_edits_to_image(self, image_path, edits, output_path):
        """
        Apply text edits directly to an image
        All coordinates are in image space - no conversion needed!

        Args:
            image_path: Path to the image file
            edits: List of edit operations with bbox, text, font_size, etc.
            output_path: Path to save the edited image

        Returns:
            Path to the edited image
        """
        try:
            # Load image
            img = Image.open(image_path)

            # Convert to RGB if needed
            if img.mode != 'RGB':
                img = img.convert('RGB')

            draw = ImageDraw.Draw(img)

            print(f"Editing image: {image_path}")
            print(f"Image size: {img.size}")
            print(f"Number of edits: {len(edits)}")

            for idx, edit in enumerate(edits):
                try:
                    print(f"\nProcessing edit {idx + 1}/{len(edits)}")

                    bbox = edit.get('bbox')
                    text = edit.get('text', '')
                    font_size = edit.get('font_size', 12)
                    font_family = edit.get('font_family', 'Arial')
                    color = edit.get('color', (0, 0, 0))  # Default black

                    if not bbox or not text:
                        print(f"  Skipping edit - missing bbox or text")
                        continue

                    # bbox is [x0, y0, x1, y1] - already in image coordinates!
                    x0, y0, x1, y1 = bbox

                    print(f"  Bbox: {bbox}")
                    print(f"  Text: '{text[:50]}...' " if len(text) > 50 else f"  Text: '{text}'")
                    print(f"  Font: {font_family}, size: {font_size:.1f}")

                    # Step 1: Clear the region with white rectangle
                    draw.rectangle(
                        [(x0, y0), (x1, y1)],
                        fill=(255, 255, 255)
                    )
                    print(f"  Cleared region")

                    # Step 2: Load font
                    try:
                        font_path = self.font_paths.get(font_family)
                        if font_path:
                            font = ImageFont.truetype(font_path, int(font_size))
                            print(f"  Using TrueType font: {font_path}")
                        else:
                            # Use default font
                            font = ImageFont.load_default()
                            print(f"  Using default font")
                    except Exception as e:
                        print(f"  Error loading font: {e}, using default")
                        font = ImageFont.load_default()

                    # Step 3: Draw text
                    # Position at top-left of bbox
                    text_position = (x0, y0)
                    draw.text(
                        text_position,
                        text,
                        fill=color,
                        font=font
                    )
                    print(f"  Text drawn at {text_position}")

                except Exception as e:
                    print(f"ERROR in edit {idx + 1}: {str(e)}")
                    import traceback
                    traceback.print_exc()
                    continue

            # Save the edited image
            img.save(output_path, 'PNG')
            print(f"\nSaved edited image to: {output_path}")

            return output_path

        except Exception as e:
            print(f"Error editing image: {str(e)}")
            import traceback
            traceback.print_exc()
            raise Exception(f"Error editing image: {str(e)}")

    def images_to_pdf(self, image_paths, output_pdf_path):
        """
        Convert a list of edited images back to a PDF with high quality

        Args:
            image_paths: List of paths to image files (one per page)
            output_pdf_path: Path to save the PDF

        Returns:
            Path to the created PDF
        """
        try:
            if not image_paths:
                raise ValueError("No images to convert")

            # Open the first image
            images = []
            for img_path in image_paths:
                img = Image.open(img_path)
                # Convert to RGB if needed
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                images.append(img)

            # Save as PDF with high quality settings
            if len(images) == 1:
                images[0].save(
                    output_pdf_path,
                    'PDF',
                    resolution=300.0,
                    quality=95
                )
            else:
                images[0].save(
                    output_pdf_path,
                    'PDF',
                    save_all=True,
                    append_images=images[1:],
                    resolution=300.0,
                    quality=95
                )

            print(f"Converted {len(images)} images to PDF: {output_pdf_path}")
            return output_pdf_path

        except Exception as e:
            print(f"Error converting images to PDF: {str(e)}")
            import traceback
            traceback.print_exc()
            raise Exception(f"Error converting images to PDF: {str(e)}")
