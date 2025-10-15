import re

class MarkdownConverter:
    """Converts text regions with formatting info to markdown"""

    def __init__(self):
        pass

    def convert_regions_to_markdown(self, regions):
        """
        Convert analyzed text regions to markdown format
        Preserves bold, italic, and other formatting

        Args:
            regions: List of analyzed text regions with font properties

        Returns:
            str: Markdown formatted text
        """
        markdown_lines = []

        for region in regions:
            text = region.get('text', '').strip()
            if not text:
                continue

            font_weight = region.get('font_weight', 'normal')
            font_style = region.get('font_style', 'normal')
            font_size = region.get('font_size', 12)

            # Apply formatting based on detected properties
            formatted_text = text

            # Apply bold
            if font_weight == 'bold':
                formatted_text = f"**{formatted_text}**"

            # Apply italic
            if font_style == 'italic':
                formatted_text = f"*{formatted_text}*"

            # Detect if this might be a heading based on font size
            # Larger fonts are likely headings
            if font_size > 18:
                formatted_text = f"# {formatted_text}"
            elif font_size > 14:
                formatted_text = f"## {formatted_text}"

            markdown_lines.append(formatted_text)

        return '\n\n'.join(markdown_lines)

    def region_to_markdown(self, text, font_weight='normal', font_style='normal'):
        """
        Convert a single text region to markdown

        Args:
            text: The text content
            font_weight: 'bold' or 'normal'
            font_style: 'italic' or 'normal'

        Returns:
            str: Markdown formatted text
        """
        formatted_text = text

        # Apply bold
        if font_weight == 'bold':
            formatted_text = f"**{formatted_text}**"

        # Apply italic
        if font_style == 'italic':
            formatted_text = f"*{formatted_text}*"

        return formatted_text

    def extract_markdown_formatting(self, markdown_text):
        """
        Extract formatting information from markdown text
        Returns the plain text and formatting flags

        Args:
            markdown_text: Text in markdown format

        Returns:
            dict: {
                'text': plain text without markdown,
                'is_bold': bool,
                'is_italic': bool,
                'is_heading': bool,
                'heading_level': int or None
            }
        """
        text = markdown_text
        is_bold = False
        is_italic = False
        is_heading = False
        heading_level = None

        # Check for headings
        heading_match = re.match(r'^(#{1,6})\s+(.+)$', text)
        if heading_match:
            heading_level = len(heading_match.group(1))
            text = heading_match.group(2)
            is_heading = True

        # Check for bold (**text**)
        if re.search(r'\*\*([^\*]+)\*\*', text):
            is_bold = True
            text = re.sub(r'\*\*([^\*]+)\*\*', r'\1', text)

        # Check for italic (*text* but not **)
        if re.search(r'(?<!\*)\*([^\*]+)\*(?!\*)', text):
            is_italic = True
            text = re.sub(r'(?<!\*)\*([^\*]+)\*(?!\*)', r'\1', text)

        return {
            'text': text,
            'is_bold': is_bold,
            'is_italic': is_italic,
            'is_heading': is_heading,
            'heading_level': heading_level
        }
