import React, { useState, useRef, useEffect } from 'react';
import './EditableTextRegion.css';

function EditableTextRegion({ region, index, onTextChange, initialText, imageDisplayScale = 1.0 }) {
  const [isEditing, setIsEditing] = useState(false);
  const [text, setText] = useState(initialText);
  const textareaRef = useRef(null);

  useEffect(() => {
    setText(initialText);
  }, [initialText]);

  useEffect(() => {
    if (isEditing && textareaRef.current) {
      textareaRef.current.focus();
      textareaRef.current.select();
      // Auto-adjust height based on content
      adjustTextareaHeight();
    }
  }, [isEditing]);

  const adjustTextareaHeight = () => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
    }
  };

  const handleClick = () => {
    setIsEditing(true);
  };

  const handleChange = (e) => {
    setText(e.target.value);
    adjustTextareaHeight();
  };

  const handleBlur = () => {
    setIsEditing(false);
    if (text !== initialText) {
      onTextChange(index, text);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Escape') {
      setText(initialText);
      setIsEditing(false);
    } else if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleBlur();
    }
  };

  const bbox = region.bbox;
  const width = (bbox[2] - bbox[0]) * imageDisplayScale;
  const height = (bbox[3] - bbox[1]) * imageDisplayScale;

  // Map font family to web-safe fonts
  const fontFamilyMap = {
    'Arial': 'Arial, sans-serif',
    'Helvetica': 'Helvetica, Arial, sans-serif',
    'Times New Roman': '"Times New Roman", Times, serif',
    'Times': 'Times, serif',
    'Courier': '"Courier New", Courier, monospace',
    'Courier New': '"Courier New", Courier, monospace',
    'Georgia': 'Georgia, serif',
    'Verdana': 'Verdana, sans-serif'
  };

  const fontFamily = fontFamilyMap[region.font_family] || 'Arial, sans-serif';
  const fontSize = region.font_size * imageDisplayScale;
  const fontWeight = region.font_weight === 'bold' ? 'bold' : 'normal';
  const fontStyle = region.font_style === 'italic' ? 'italic' : 'normal';

  // Base style for the container
  const baseStyle = {
    left: `${bbox[0] * imageDisplayScale}px`,
    top: `${bbox[1] * imageDisplayScale}px`,
    width: isEditing ? 'auto' : `${width}px`,
    minWidth: isEditing ? `${Math.max(width, 200)}px` : `${width}px`,
    height: isEditing ? 'auto' : `${height}px`,
    minHeight: `${height}px`,
  };

  const style = {
    ...baseStyle,
    fontSize: `${fontSize}px`,
    fontFamily: fontFamily,
    fontWeight: fontWeight,
    fontStyle: fontStyle,
  };

  return (
    <div
      className={`editable-text-region ${isEditing ? 'editing' : ''}`}
      style={style}
      onClick={handleClick}
      title={isEditing ? '' : `Click to edit: ${region.text}`}
    >
      {isEditing && (
        <textarea
          ref={textareaRef}
          value={text}
          onChange={handleChange}
          onBlur={handleBlur}
          onKeyDown={handleKeyDown}
          className="text-editor"
          style={{
            fontSize: `${fontSize}px`,
            fontFamily: fontFamily,
            fontWeight: fontWeight,
            fontStyle: fontStyle
          }}
        />
      )}
    </div>
  );
}

export default EditableTextRegion;
