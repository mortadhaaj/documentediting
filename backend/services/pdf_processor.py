import fitz  # PyMuPDF
import os
from PIL import Image
import io

class PDFProcessor:
    """Handles PDF rendering, metadata extraction, and manipulation"""

    def __init__(self):
        self.dpi = 300  # High DPI for better quality (was 150)

    def _map_font_name(self, font_name):
        """Map font names to PyMuPDF base fonts"""
        # Convert to lowercase for comparison
        font_lower = font_name.lower()

        # Map common font names to PyMuPDF standard font names
        # Use full Base-14 PDF font names that PyMuPDF recognizes
        font_map = {
            'arial': 'Helvetica',
            'helvetica': 'Helvetica',
            'helv': 'Helvetica',
            'times': 'Times-Roman',
            'timesnewroman': 'Times-Roman',
            'times new roman': 'Times-Roman',
            'times-roman': 'Times-Roman',
            'courier': 'Courier',
            'couriernew': 'Courier',
            'courier new': 'Courier',
        }

        # Try direct match
        if font_lower in font_map:
            return font_map[font_lower]

        # Try partial match
        for key, value in font_map.items():
            if key in font_lower:
                return value

        # Check for bold/italic variants
        if 'bold' in font_lower or 'bd' in font_lower:
            if 'times' in font_lower:
                return 'Times-Bold'
            elif 'helv' in font_lower or 'arial' in font_lower:
                return 'Helvetica-Bold'
            elif 'cour' in font_lower:
                return 'Courier-Bold'

        if 'italic' in font_lower or 'oblique' in font_lower or 'it' in font_lower:
            if 'times' in font_lower:
                return 'Times-Italic'
            elif 'helv' in font_lower or 'arial' in font_lower:
                return 'Helvetica-Oblique'
            elif 'cour' in font_lower:
                return 'Courier-Oblique'

        # Default to Helvetica
        return 'Helvetica'

    def get_metadata(self, pdf_path):
        """Extract metadata from PDF"""
        try:
            doc = fitz.open(pdf_path)
            metadata = {
                'page_count': len(doc),
                'title': doc.metadata.get('title', ''),
                'author': doc.metadata.get('author', ''),
                'subject': doc.metadata.get('subject', ''),
                'pages': []
            }

            # Get dimensions for each page
            for page_num in range(len(doc)):
                page = doc[page_num]
                metadata['pages'].append({
                    'page_number': page_num + 1,
                    'width': page.rect.width,
                    'height': page.rect.height
                })

            doc.close()
            return metadata
        except Exception as e:
            raise Exception(f"Error reading PDF metadata: {str(e)}")

    def render_page(self, pdf_path, page_num, output_folder):
        """Render a PDF page to an image"""
        try:
            doc = fitz.open(pdf_path)

            if page_num < 0 or page_num >= len(doc):
                raise ValueError(f"Invalid page number: {page_num}")

            page = doc[page_num]

            # Render page to pixmap
            mat = fitz.Matrix(self.dpi / 72, self.dpi / 72)
            pix = page.get_pixmap(matrix=mat, alpha=False)

            # Save as PNG
            output_filename = f"page_{page_num}.png"
            output_path = os.path.join(output_folder, output_filename)
            pix.save(output_path)

            doc.close()
            return output_path
        except Exception as e:
            raise Exception(f"Error rendering PDF page: {str(e)}")

    def get_page_dimensions(self, pdf_path, page_num):
        """Get dimensions of a specific page"""
        try:
            doc = fitz.open(pdf_path)
            page = doc[page_num]
            dimensions = {
                'width': page.rect.width,
                'height': page.rect.height
            }
            doc.close()
            return dimensions
        except Exception as e:
            raise Exception(f"Error getting page dimensions: {str(e)}")

    def extract_text_with_properties(self, pdf_path, page_num):
        """Extract text from PDF with their exact properties (font, size, color, position)"""
        try:
            doc = fitz.open(pdf_path)
            page = doc[page_num]
            page_height = page.rect.height

            # Get text blocks with detailed information
            blocks = page.get_text("dict", flags=11)["blocks"]

            text_items = []
            for block in blocks:
                if block["type"] == 0:  # Text block
                    for line in block["lines"]:
                        for span in line["spans"]:
                            # Scale coordinates from PDF space to image space
                            # PDF: Y=0 at bottom, increases upward
                            # Image: Y=0 at top, increases downward
                            scale_factor = self.dpi / 72
                            bbox = span["bbox"]

                            # Flip Y coordinates for bbox
                            scaled_bbox = [
                                bbox[0] * scale_factor,                      # x0
                                (page_height - bbox[3]) * scale_factor,      # y0 (flip: use bottom)
                                bbox[2] * scale_factor,                      # x1
                                (page_height - bbox[1]) * scale_factor       # y1 (flip: use top)
                            ]

                            # Flip Y coordinate for origin (baseline)
                            origin_image = [
                                span["origin"][0] * scale_factor,
                                (page_height - span["origin"][1]) * scale_factor
                            ]

                            text_items.append({
                                "bbox": scaled_bbox,
                                "text": span["text"],
                                "font": span["font"],
                                "size": span["size"] * scale_factor,
                                "color": span["color"],
                                "flags": span["flags"],
                                "origin": origin_image
                            })

            doc.close()
            return text_items
        except Exception as e:
            raise Exception(f"Error extracting text with properties: {str(e)}")

    def apply_edits(self, pdf_path, edits, output_folder):
        """Apply text edits to PDF and save"""
        try:
            doc = fitz.open(pdf_path)

            # Calculate scale factor to convert from rendered image coordinates to PDF coordinates
            # Images are rendered at self.dpi (150), PDF coordinates are at 72 DPI
            scale_factor = 72 / self.dpi

            # Group edits by page
            edits_by_page = {}
            for edit in edits:
                page_num = edit.get('page', 0)
                if page_num not in edits_by_page:
                    edits_by_page[page_num] = []
                edits_by_page[page_num].append(edit)

            # Apply edits to each page
            for page_num, page_edits in edits_by_page.items():
                if page_num >= len(doc):
                    continue

                page = doc[page_num]
                page_height_pdf = page.rect.height  # PDF page height
                page_height_image = page_height_pdf * (self.dpi / 72)  # Image height

                # Check if PDF has rotation or non-standard coordinate system
                rotation = page.rotation

                # Check the MediaBox to see if coordinates are flipped
                mediabox = page.mediabox
                print(f"Editing page {page_num} with {len(page_edits)} edit(s)")
                print(f"  Page height: PDF={page_height_pdf}, Image={page_height_image}")
                print(f"  Rotation: {rotation}, MediaBox: {mediabox}")

                for edit_idx, edit in enumerate(page_edits):
                    try:
                        print(f"Processing edit {edit_idx + 1}/{len(page_edits)} on page {page_num}")

                        # Convert coordinates from image space to PDF space
                        bbox = edit.get('bbox')
                        scaled_bbox = None

                        if bbox:
                            # bbox is in image coordinates [x0, y0, x1, y1]
                            # Image: Y=0 at top, increases downward
                            # PDF: Y=0 at bottom, increases upward
                            # Need to: 1) Scale, 2) Flip Y-axis
                            scaled_bbox = [
                                bbox[0] * scale_factor,                           # x0
                                (page_height_image - bbox[3]) * scale_factor,    # y0 (PDF: flip bottom of bbox)
                                bbox[2] * scale_factor,                           # x1
                                (page_height_image - bbox[1]) * scale_factor     # y1 (PDF: flip top of bbox)
                            ]

                            print(f"  Bbox: image={bbox} -> PDF={scaled_bbox}")
                            rect = fitz.Rect(scaled_bbox)

                            # Draw white rectangle to cover old text
                            page.draw_rect(rect, color=(1, 1, 1), fill=(1, 1, 1))
                            print(f"  Cleared region: {scaled_bbox}")

                        # Insert new text with original properties
                        text = edit.get('text', '')
                        print(f"  Inserting text: '{text[:50]}...' " if len(text) > 50 else f"  Inserting text: '{text}'")

                        # Use original font size or scale estimated size
                        font_size = edit.get('font_size', 12) * scale_factor

                        # Get font name - use actual PDF font if available
                        font_name = edit.get('font_name')
                        if font_name:
                            # Try to use the original font, but fallback to base font if not available
                            # Extract base font name (remove subset prefix like "ABCDEE+")
                            if '+' in font_name:
                                base_font = font_name.split('+')[1]
                            else:
                                base_font = font_name

                            # Map to PyMuPDF font names
                            font_name = self._map_font_name(base_font)
                        else:
                            # Fallback to estimated font family
                            font_name = edit.get('font_family', 'helv')
                            font_name = self._map_font_name(font_name)

                        # Get color (RGB format from PDF color integer)
                        color_int = edit.get('font_color', 0)
                        print(f"  Color from edit: {color_int} (0x{color_int:06X})")

                        # Convert integer color to RGB tuple (0-1 range)
                        # Default to black for 0, None, or white (0xFFFFFF)
                        if color_int is None or color_int == 0xFFFFFF or color_int == 0:
                            text_color = (0, 0, 0)  # Default to black
                            print(f"  Using default black color")
                        else:
                            r = ((color_int >> 16) & 0xFF) / 255.0
                            g = ((color_int >> 8) & 0xFF) / 255.0
                            b = (color_int & 0xFF) / 255.0
                            text_color = (r, g, b)
                            print(f"  Decoded color: RGB({r:.2f}, {g:.2f}, {b:.2f})")

                        # Insert text using textbox for better control
                        if bbox:
                            # Use the cleared bbox as the textbox
                            textbox_rect = fitz.Rect(scaled_bbox)
                            print(f"  Textbox rect (from bbox): {textbox_rect}")
                        else:
                            # Create textbox from position
                            textbox_rect = fitz.Rect(
                                scaled_position[0],
                                scaled_position[1] - font_size * 1.2,
                                scaled_position[0] + 500,
                                scaled_position[1] + font_size * 0.3
                            )
                            print(f"  Textbox rect (from position): {textbox_rect}")

                        # Try insert_textbox
                        result = page.insert_textbox(
                            textbox_rect,
                            text,
                            fontsize=font_size,
                            fontname=font_name,
                            color=text_color,
                            align=0  # Left align
                        )

                        print(f"  Text '{text}' inserted with textbox")
                        print(f"  Font: {font_name}, size: {font_size:.1f}, color: {text_color}")
                        print(f"  insert_textbox result: {result} (negative=success, positive=overflow)")

                        if result > 0:
                            print(f"  WARNING: Text overflow by {result:.1f} points!")

                    except Exception as e:
                        # Log the error but continue with other edits
                        print(f"ERROR applying edit {edit_idx + 1}: {str(e)}")
                        print(f"Edit details: {edit}")
                        import traceback
                        traceback.print_exc()
                        continue

            # Save edited PDF
            output_filename = f"edited_{os.path.basename(pdf_path)}"
            output_path = os.path.join(output_folder, output_filename)

            # Use incremental=False to ensure all changes are written
            # Use expand=True to ensure embedded resources are properly saved
            print(f"Saving PDF with {len(edits_by_page)} modified page(s)...")
            doc.save(output_path,
                    garbage=4,  # Maximum garbage collection
                    deflate=True,  # Compress
                    clean=True,  # Clean and optimize
                    incremental=False,  # Force complete rewrite
                    expand=True)  # Expand/decompress

            original_size = os.path.getsize(pdf_path)
            edited_size = os.path.getsize(output_path)
            print(f"Original PDF size: {original_size} bytes")
            print(f"Edited PDF size: {edited_size} bytes")
            print(f"PDF saved successfully to: {output_path}")

            doc.close()
            return output_path
        except Exception as e:
            print(f"Error applying edits to PDF: {str(e)}")
            import traceback
            traceback.print_exc()
            raise Exception(f"Error applying edits to PDF: {str(e)}")
