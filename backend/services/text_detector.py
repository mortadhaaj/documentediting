import cv2
import numpy as np
import pytesseract
from PIL import Image

class TextDetector:
    """Detects text regions in images using computer vision"""

    def __init__(self):
        self.min_text_size = 10
        self.padding = 5

    def detect_regions(self, image_path):
        """
        Detect text regions in an image using Tesseract
        Returns list of bounding boxes with confidence scores
        """
        try:
            # Read image
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError(f"Could not read image: {image_path}")

            # Convert to RGB
            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

            # Use Tesseract to detect text regions at line level
            # level 4 = line, level 5 = word
            data = pytesseract.image_to_data(rgb, output_type=pytesseract.Output.DICT, lang='eng+ara')

            regions = []
            n_boxes = len(data['text'])

            # Group by line number to get complete lines
            lines = {}
            for i in range(n_boxes):
                level = data['level'][i]
                block_num = data['block_num'][i]
                par_num = data['par_num'][i]
                line_num = data['line_num'][i]
                word_num = data['word_num'][i]

                text = data['text'][i].strip()
                confidence = float(data['conf'][i])

                # Only process word-level data (level 5)
                if level == 5 and text and confidence > 0:
                    x, y, w, h = data['left'][i], data['top'][i], data['width'][i], data['height'][i]

                    # Skip very small regions
                    if w < self.min_text_size or h < self.min_text_size:
                        continue

                    # Create unique line identifier
                    line_id = f"{block_num}_{par_num}_{line_num}"

                    if line_id not in lines:
                        lines[line_id] = []

                    lines[line_id].append({
                        'bbox': [x, y, x + w, y + h],
                        'text': text,
                        'confidence': confidence / 100.0
                    })

            # Merge words into lines
            for line_id, words in lines.items():
                if not words:
                    continue

                # Calculate bounding box for entire line
                min_x = min(w['bbox'][0] for w in words)
                min_y = min(w['bbox'][1] for w in words)
                max_x = max(w['bbox'][2] for w in words)
                max_y = max(w['bbox'][3] for w in words)

                # Average confidence
                avg_conf = sum(w['confidence'] for w in words) / len(words)

                # Combine text
                combined_text = ' '.join(w['text'] for w in words)

                regions.append({
                    'bbox': [min_x, min_y, max_x, max_y],
                    'confidence': avg_conf,
                    'text_preview': combined_text[:50]
                })

            return regions
        except Exception as e:
            raise Exception(f"Error detecting text regions: {str(e)}")

    def _merge_nearby_regions(self, regions, horizontal_threshold=30, vertical_threshold=15):
        """Merge text regions that are close together (same line or paragraph)"""
        if not regions:
            return []

        # Sort by vertical position, then horizontal
        regions.sort(key=lambda r: (r['bbox'][1], r['bbox'][0]))

        merged = []
        current_line = [regions[0]]

        for i in range(1, len(regions)):
            curr = regions[i]
            prev = current_line[-1]  # Compare with last in current line, not just previous

            # Check if on same line (similar y-coordinate)
            y_diff = abs(curr['bbox'][1] - prev['bbox'][1])
            x_gap = curr['bbox'][0] - prev['bbox'][2]

            # Check height similarity
            curr_height = curr['bbox'][3] - curr['bbox'][1]
            prev_height = prev['bbox'][3] - prev['bbox'][1]
            height_diff = abs(curr_height - prev_height)

            # Only merge if on same line with similar height and close together
            if y_diff < vertical_threshold and x_gap < horizontal_threshold and height_diff < 10:
                # Same line - add to current line
                current_line.append(curr)
            else:
                # New line - merge previous line and start new one
                if len(current_line) > 0:
                    merged.append(self._merge_regions(current_line))
                current_line = [curr]

        # Don't forget the last line
        if len(current_line) > 0:
            merged.append(self._merge_regions(current_line))

        return merged

    def _merge_regions(self, regions):
        """Merge multiple regions into one"""
        if len(regions) == 1:
            return regions[0]

        # Find bounding box that encompasses all regions
        min_x = min(r['bbox'][0] for r in regions)
        min_y = min(r['bbox'][1] for r in regions)
        max_x = max(r['bbox'][2] for r in regions)
        max_y = max(r['bbox'][3] for r in regions)

        # Average confidence
        avg_confidence = sum(r['confidence'] for r in regions) / len(regions)

        return {
            'bbox': [min_x, min_y, max_x, max_y],
            'confidence': avg_confidence,
            'merged_count': len(regions)
        }

    def extract_text_from_region(self, image_path, region):
        """
        Extract text from a specific region using Tesseract
        This is a fallback - user's OCR module should replace this
        """
        try:
            # Read image
            img = cv2.imread(image_path)
            bbox = region['bbox']

            # Crop region with padding
            x1, y1, x2, y2 = bbox
            x1 = max(0, x1 - self.padding)
            y1 = max(0, y1 - self.padding)
            x2 = min(img.shape[1], x2 + self.padding)
            y2 = min(img.shape[0], y2 + self.padding)

            crop = img[y1:y2, x1:x2]

            # Convert to PIL Image
            crop_rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(crop_rgb)

            # Extract text
            text = pytesseract.image_to_string(pil_img, lang='eng+ara')

            return text.strip()
        except Exception as e:
            raise Exception(f"Error extracting text from region: {str(e)}")

    def get_region_crop(self, image_path, region):
        """
        Get cropped image for a region (to pass to user's OCR module)
        Returns PIL Image
        """
        try:
            img = cv2.imread(image_path)
            bbox = region['bbox']

            x1, y1, x2, y2 = bbox
            x1 = max(0, x1 - self.padding)
            y1 = max(0, y1 - self.padding)
            x2 = min(img.shape[1], x2 + self.padding)
            y2 = min(img.shape[0], y2 + self.padding)

            crop = img[y1:y2, x1:x2]
            crop_rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)

            return Image.fromarray(crop_rgb)
        except Exception as e:
            raise Exception(f"Error getting region crop: {str(e)}")
