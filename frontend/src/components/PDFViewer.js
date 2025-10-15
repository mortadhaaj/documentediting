import React, { useState, useEffect, useRef } from 'react';
import { getPageImage, analyzePage, saveEditedPDF } from '../services/api';
import EditableTextRegion from './EditableTextRegion';
import './PDFViewer.css';

function PDFViewer({ filename, currentPage, metadata, setIsAnalyzing }) {
  const [pageImageUrl, setPageImageUrl] = useState(null);
  const [textRegions, setTextRegions] = useState([]);
  const [isEditing, setIsEditing] = useState(false);
  const [hasAnalyzed, setHasAnalyzed] = useState(false);
  const [editedRegions, setEditedRegions] = useState({});
  const [isSaving, setIsSaving] = useState(false);
  const containerRef = useRef(null);
  const [scale, setScale] = useState(1.0);
  const imageRef = useRef(null);
  const [imageDisplayScale, setImageDisplayScale] = useState(1.0);

  useEffect(() => {
    // Load page image
    const imageUrl = getPageImage(filename, currentPage);
    setPageImageUrl(imageUrl);
    setTextRegions([]);
    setHasAnalyzed(false);
    setIsEditing(false);
    setImageDisplayScale(1.0);
  }, [filename, currentPage]);

  const handleImageLoad = (e) => {
    // Calculate scale factor between natural size and displayed size
    const img = e.target;
    const displayScale = img.width / img.naturalWidth;
    setImageDisplayScale(displayScale);
  };

  const handleAnalyze = async () => {
    setIsAnalyzing(true);
    try {
      const result = await analyzePage(filename, currentPage);
      if (result.success) {
        setTextRegions(result.regions);
        setHasAnalyzed(true);
      }
    } catch (error) {
      console.error('Error analyzing page:', error);
      alert('Failed to analyze page. Please try again.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleEnableEditing = () => {
    if (!hasAnalyzed) {
      alert('Please analyze the page first');
      return;
    }
    setIsEditing(true);
  };

  const handleTextChange = (index, newText) => {
    setEditedRegions({
      ...editedRegions,
      [index]: newText
    });
  };

  const handleSave = async () => {
    if (Object.keys(editedRegions).length === 0) {
      alert('No changes to save');
      return;
    }

    setIsSaving(true);
    try {
      // Prepare edits for backend
      const edits = Object.entries(editedRegions).map(([index, newText]) => {
        const region = textRegions[parseInt(index)];
        return {
          page: currentPage,
          bbox: region.bbox,
          text: newText,
          font_size: region.font_size,
          font_family: region.font_family,
          color: region.color,  // Send the detected color
          font_name: region.font_name,
          font_color: region.font_color,
          font_flags: region.font_flags,
          origin: region.origin,
          position: region.origin || [region.bbox[0], region.bbox[1]]
        };
      });

      await saveEditedPDF(filename, edits);
      alert('PDF saved successfully!');
      setEditedRegions({});
    } catch (error) {
      console.error('Error saving PDF:', error);
      alert('Failed to save PDF. Please try again.');
    } finally {
      setIsSaving(false);
    }
  };

  const handleZoomIn = () => {
    setScale(prevScale => Math.min(prevScale + 0.1, 2.0));
  };

  const handleZoomOut = () => {
    setScale(prevScale => Math.max(prevScale - 0.1, 0.5));
  };

  const handleResetZoom = () => {
    setScale(1.0);
  };

  return (
    <div className="pdf-viewer">
      <div className="viewer-controls">
        <div className="control-group">
          <button onClick={handleAnalyze} className="control-button primary" disabled={hasAnalyzed}>
            {hasAnalyzed ? '✓ Analyzed' : 'Analyze Page'}
          </button>

          <button
            onClick={handleEnableEditing}
            className="control-button"
            disabled={!hasAnalyzed || isEditing}
          >
            {isEditing ? '✓ Editing Enabled' : 'Enable Editing'}
          </button>

          {isEditing && (
            <button
              onClick={handleSave}
              className="control-button success"
              disabled={isSaving || Object.keys(editedRegions).length === 0}
            >
              {isSaving ? 'Saving...' : `Save Changes (${Object.keys(editedRegions).length})`}
            </button>
          )}
        </div>

        <div className="control-group zoom-controls">
          <button onClick={handleZoomOut} className="control-button small">-</button>
          <span className="zoom-level">{Math.round(scale * 100)}%</span>
          <button onClick={handleZoomIn} className="control-button small">+</button>
          <button onClick={handleResetZoom} className="control-button small">Reset</button>
        </div>
      </div>

      <div className="viewer-container" ref={containerRef}>
        <div className="page-wrapper" style={{ transform: `scale(${scale})`, transformOrigin: 'top left' }}>
          {pageImageUrl && (
            <img
              ref={imageRef}
              src={pageImageUrl}
              alt={`Page ${currentPage + 1}`}
              className="page-image"
              onLoad={handleImageLoad}
            />
          )}

          {isEditing && textRegions.map((region, index) => (
            <EditableTextRegion
              key={index}
              region={region}
              index={index}
              onTextChange={handleTextChange}
              initialText={editedRegions[index] || region.text}
              imageDisplayScale={imageDisplayScale}
            />
          ))}

          {!isEditing && hasAnalyzed && (
            <div className="text-regions-overlay">
              {textRegions.map((region, index) => (
                <div
                  key={index}
                  className="text-region-box"
                  style={{
                    left: `${region.bbox[0] * imageDisplayScale}px`,
                    top: `${region.bbox[1] * imageDisplayScale}px`,
                    width: `${(region.bbox[2] - region.bbox[0]) * imageDisplayScale}px`,
                    height: `${(region.bbox[3] - region.bbox[1]) * imageDisplayScale}px`
                  }}
                  title={region.text}
                />
              ))}
            </div>
          )}
        </div>
      </div>

      {hasAnalyzed && (
        <div className="analysis-info">
          <p>Found {textRegions.length} text regions</p>
          {isEditing && (
            <p className="edit-hint">Click on any text region to edit it</p>
          )}
        </div>
      )}
    </div>
  );
}

export default PDFViewer;
