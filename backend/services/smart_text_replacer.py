import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

class SmartTextReplacer:
    """
    Intelligently replaces text while preserving the background
    Uses inpainting to reconstruct the background instead of white clearing
    """

    def __init__(self):
        pass

    def replace_text_preserve_background(self, img_pil, bbox, new_text, font_size, font_path=None, color=(0, 0, 0)):
        """
        Replace text in a region while preserving/reconstructing the background

        Args:
            img_pil: PIL Image
            bbox: [x0, y0, x1, y1] in image coordinates
            new_text: The new text to insert
            font_size: Font size in pixels
            font_path: Path to TrueType font (optional)
            color: Text color as RGB tuple

        Returns:
            Modified PIL Image
        """
        try:
            # Convert PIL to OpenCV format
            img_cv = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)

            x0, y0, x1, y1 = [int(c) for c in bbox]

            # Create a mask for the text region
            mask = np.zeros(img_cv.shape[:2], dtype=np.uint8)

            # Expand the region slightly to ensure we get all the old text
            padding = 2
            mask_y0 = max(0, y0 - padding)
            mask_y1 = min(img_cv.shape[0], y1 + padding)
            mask_x0 = max(0, x0 - padding)
            mask_x1 = min(img_cv.shape[1], x1 + padding)

            mask[mask_y0:mask_y1, mask_x0:mask_x1] = 255

            # Use OpenCV inpainting to reconstruct the background
            # This intelligently fills in the masked region based on surrounding pixels
            print(f"    Inpainting region to reconstruct background...")
            inpainted = cv2.inpaint(img_cv, mask, inpaintRadius=3, flags=cv2.INPAINT_TELEA)

            # Convert back to PIL
            img_pil = Image.fromarray(cv2.cvtColor(inpainted, cv2.COLOR_BGR2RGB))

            # Now draw the new text on top
            draw = ImageDraw.Draw(img_pil)

            # Load font
            try:
                if font_path:
                    font = ImageFont.truetype(font_path, font_size)
                else:
                    font = ImageFont.load_default()
            except:
                font = ImageFont.load_default()

            # For white or very light text, add a subtle outline for better visibility
            if all(c > 200 for c in color):
                # Draw text with a dark outline for visibility
                outline_color = (50, 50, 50)  # Dark gray outline
                for adj_x in [-1, 0, 1]:
                    for adj_y in [-1, 0, 1]:
                        if adj_x != 0 or adj_y != 0:
                            draw.text((x0 + adj_x, y0 + adj_y), new_text, fill=outline_color, font=font)
                print(f"    Added outline for white text")

            # Draw the new text
            draw.text((x0, y0), new_text, fill=color, font=font)

            print(f"    Background preserved and new text drawn")
            return img_pil

        except Exception as e:
            print(f"    Error in smart text replacement: {e}")
            print(f"    Falling back to simple white clearing...")

            # Fallback to simple approach
            draw = ImageDraw.Draw(img_pil)
            draw.rectangle([(x0, y0), (x1, y1)], fill=(255, 255, 255))

            try:
                if font_path:
                    font = ImageFont.truetype(font_path, font_size)
                else:
                    font = ImageFont.load_default()
            except:
                font = ImageFont.load_default()

            draw.text((x0, y0), new_text, fill=color, font=font)
            return img_pil

    def replace_text_smart_fill(self, img_pil, bbox, new_text, font_size, font_path=None, color=(0, 0, 0)):
        """
        Replace text using smart background sampling
        Samples the background color from edges and uses that instead of white

        Args:
            img_pil: PIL Image
            bbox: [x0, y0, x1, y1] in image coordinates
            new_text: The new text to insert
            font_size: Font size in pixels
            font_path: Path to TrueType font (optional)
            color: Text color as RGB tuple

        Returns:
            Modified PIL Image
        """
        try:
            img_cv = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)

            x0, y0, x1, y1 = [int(c) for c in bbox]

            # Sample background color from the edges of the bbox
            # Take pixels just outside the bbox
            margin = 5
            edge_pixels = []

            # Sample from top edge
            if y0 - margin >= 0:
                edge_pixels.extend(img_cv[y0-margin:y0, x0:x1].reshape(-1, 3).tolist())

            # Sample from bottom edge
            if y1 + margin < img_cv.shape[0]:
                edge_pixels.extend(img_cv[y1:y1+margin, x0:x1].reshape(-1, 3).tolist())

            # Sample from left edge
            if x0 - margin >= 0:
                edge_pixels.extend(img_cv[y0:y1, x0-margin:x0].reshape(-1, 3).tolist())

            # Sample from right edge
            if x1 + margin < img_cv.shape[1]:
                edge_pixels.extend(img_cv[y0:y1, x1:x1+margin].reshape(-1, 3).tolist())

            if edge_pixels:
                # Calculate median color (more robust than mean)
                bg_color_bgr = np.median(edge_pixels, axis=0).astype(int)
                bg_color_rgb = tuple(int(c) for c in bg_color_bgr[::-1])  # BGR to RGB
                print(f"    Sampled background color: {bg_color_rgb}")
            else:
                bg_color_rgb = (255, 255, 255)  # Fallback to white
                print(f"    Using default white background")

            # Convert back to PIL
            img_pil = Image.fromarray(cv2.cvtColor(img_cv, cv2.COLOR_BGR2RGB))

            # Clear with sampled background color
            draw = ImageDraw.Draw(img_pil)
            draw.rectangle([(x0, y0), (x1, y1)], fill=bg_color_rgb)

            # Draw new text
            try:
                if font_path:
                    font = ImageFont.truetype(font_path, font_size)
                else:
                    font = ImageFont.load_default()
            except:
                font = ImageFont.load_default()

            draw.text((x0, y0), new_text, fill=color, font=font)

            print(f"    Used smart background fill")
            return img_pil

        except Exception as e:
            print(f"    Error in smart fill: {e}, falling back to white")

            draw = ImageDraw.Draw(img_pil)
            draw.rectangle([(x0, y0), (x1, y1)], fill=(255, 255, 255))

            try:
                if font_path:
                    font = ImageFont.truetype(font_path, font_size)
                else:
                    font = ImageFont.load_default()
            except:
                font = ImageFont.load_default()

            draw.text((x0, y0), new_text, fill=color, font=font)
            return img_pil
