import cv2
import numpy as np
from PIL import Image, ImageFont
import os

class FontAnalyzer:
    """Analyzes text regions to estimate font properties"""

    def __init__(self):
        # Common fonts found in PDFs
        self.common_fonts = [
            'Arial', 'Helvetica', 'Times New Roman', 'Times',
            'Courier', 'Courier New', 'Georgia', 'Verdana',
            'Calibri', 'Cambria'
        ]

        # Standard font sizes in PDFs
        self.standard_sizes = [8, 9, 10, 11, 12, 14, 16, 18, 20, 24, 28, 32, 36, 48, 72]

    def analyze_text_region(self, image_path, region, text):
        """
        Analyze a text region to estimate font properties
        Returns: dict with font_size, font_family, weight, style, color
        """
        try:
            img = cv2.imread(image_path)
            bbox = region['bbox']

            # Extract region
            x1, y1, x2, y2 = [int(coord) for coord in bbox]
            crop = img[y1:y2, x1:x2]

            if crop.size == 0:
                return self._default_font_info()

            # Estimate font size from height
            font_size = self._estimate_font_size(crop, text)

            # Detect font weight (bold detection)
            font_weight = self._detect_font_weight(crop)

            # Detect font style (italic detection)
            font_style = self._detect_font_style(crop)

            # Estimate font family (serif vs sans-serif)
            font_family = self._estimate_font_family(crop)

            # Detect text color
            text_color = self._detect_text_color(crop)

            return {
                'size': font_size,
                'family': font_family,
                'weight': font_weight,
                'style': font_style,
                'color': text_color
            }
        except Exception as e:
            print(f"Error analyzing font: {str(e)}")
            return self._default_font_info()

    def _estimate_font_size(self, crop, text):
        """
        Estimate font size based on character height
        Returns the height in pixels (image coordinates)
        """
        try:
            # The crop height gives us a good estimate of the line height
            # which includes ascenders and descenders
            crop_height = crop.shape[0]

            # Convert to grayscale
            gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

            # Get vertical projection to find text height
            _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

            # Find contours to get character heights
            contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            if not contours:
                # Use crop height as fallback
                return float(crop_height)

            # Get capital letter heights (uppercase or tall characters)
            # These give the best indication of font size
            heights = []
            for contour in contours:
                _, _, _, h = cv2.boundingRect(contour)
                if h > 5:  # Filter noise
                    heights.append(h)

            if not heights:
                return float(crop_height)

            # Use the maximum height as this represents capital letters or ascenders
            # which are closer to the actual font size
            max_height = np.max(heights)

            # Font size in PDFs is typically measured in a way that the capital
            # height is about 70% of the font size. Adjust accordingly.
            estimated_font_size = max_height / 0.7

            # Return the estimated font size in pixels (image coordinates)
            return float(estimated_font_size)
        except Exception as e:
            print(f"Error estimating font size: {str(e)}")
            return 12

    def _detect_font_weight(self, crop):
        """
        Detect if text is bold based on stroke thickness
        Returns: 'bold' or 'normal'
        """
        try:
            gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
            _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

            # Calculate ratio of black pixels to white pixels
            total_pixels = binary.size
            black_pixels = np.sum(binary == 255)
            black_ratio = black_pixels / total_pixels

            # Bold text typically has more black pixels (thicker strokes)
            # This is a heuristic threshold
            if black_ratio > 0.3:
                return 'bold'
            else:
                return 'normal'
        except Exception as e:
            print(f"Error detecting font weight: {str(e)}")
            return 'normal'

    def _detect_font_style(self, crop):
        """
        Detect if text is italic based on slant angle
        Returns: 'italic' or 'normal'
        """
        try:
            gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
            _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

            # Use Hough Line Transform to detect dominant angles
            edges = cv2.Canny(binary, 50, 150)
            lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=20, minLineLength=10, maxLineGap=5)

            if lines is not None and len(lines) > 0:
                angles = []
                for line in lines:
                    x1, y1, x2, y2 = line[0]
                    if x2 != x1:  # Avoid division by zero
                        angle = np.degrees(np.arctan2(y2 - y1, x2 - x1))
                        angles.append(angle)

                if angles:
                    avg_angle = np.median(angles)
                    # Italic text typically has a slant of 10-20 degrees
                    if 10 < abs(avg_angle) < 35:
                        return 'italic'

            return 'normal'
        except Exception as e:
            print(f"Error detecting font style: {str(e)}")
            return 'normal'

    def _estimate_font_family(self, crop):
        """
        Estimate font family (serif vs sans-serif)
        Returns font name
        """
        try:
            gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
            _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

            # Serif fonts have small decorative strokes at the ends
            # Sans-serif fonts have clean, uniform strokes

            # One approach: analyze stroke endings
            # For simplicity, we'll check for complexity in character edges
            edges = cv2.Canny(binary, 50, 150)
            edge_density = np.sum(edges > 0) / edges.size

            # More complex edges suggest serif fonts
            if edge_density > 0.15:
                return 'Times New Roman'  # Serif font
            else:
                return 'Arial'  # Sans-serif font
        except Exception as e:
            print(f"Error estimating font family: {str(e)}")
            return 'Arial'

    def _detect_text_color(self, crop):
        """
        Detect the dominant text color in the region
        Handles both dark text on light background AND light text on dark background
        Returns: RGB tuple (for PIL/Pillow)
        """
        try:
            # Convert to grayscale to find text pixels
            gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

            # Try Otsu's thresholding for dark text on light background
            _, binary_inv = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

            # Also try for light text on dark background (without INV)
            _, binary_normal = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

            # Get masks for both cases
            text_mask_dark = binary_inv > 0  # Dark text pixels
            text_mask_light = binary_normal > 0  # Light text pixels

            # Count pixels in each mask
            dark_pixels_count = np.sum(text_mask_dark)
            light_pixels_count = np.sum(text_mask_light)

            # Determine which is text (usually the minority)
            if dark_pixels_count < light_pixels_count:
                # Dark text on light background
                text_mask = text_mask_dark
                text_type = "dark"
            else:
                # Light text on dark background
                text_mask = text_mask_light
                text_type = "light"

            if np.sum(text_mask) == 0:
                # No text pixels found, default to black
                return (0, 0, 0)

            # Get all text pixels (BGR format from OpenCV)
            text_pixels = crop[text_mask]

            # Calculate median color (more robust than mean)
            median_color_bgr = np.median(text_pixels, axis=0).astype(int)

            # Convert BGR to RGB for PIL
            median_color_rgb = tuple(int(c) for c in median_color_bgr[::-1])

            print(f"  Detected {text_type} text, raw color: RGB{median_color_rgb}")

            # Check if this is likely white/light text
            # If all RGB values are > 180, it's likely white text
            if all(c > 180 for c in median_color_rgb):
                print(f"  -> Forcing to pure white (255, 255, 255)")
                return (255, 255, 255)  # Force to pure white for better visibility

            # Check if it's very dark (likely black text)
            elif all(c < 60 for c in median_color_rgb):
                print(f"  -> Forcing to pure black (0, 0, 0)")
                return (0, 0, 0)  # Force to pure black

            else:
                print(f"  -> Using detected color as-is")
                return median_color_rgb

        except Exception as e:
            print(f"Error detecting text color: {str(e)}")
            return (0, 0, 0)  # Default to black

    def _default_font_info(self):
        """Return default font information"""
        return {
            'size': 12,
            'family': 'Arial',
            'weight': 'normal',
            'style': 'normal',
            'color': (0, 0, 0)
        }
