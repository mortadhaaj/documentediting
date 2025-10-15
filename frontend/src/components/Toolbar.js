import React from 'react';
import './Toolbar.css';

function Toolbar({ filename, currentPage, totalPages, onPageChange, isAnalyzing }) {
  const handlePrevPage = () => {
    if (currentPage > 0) {
      onPageChange(currentPage - 1);
    }
  };

  const handleNextPage = () => {
    if (currentPage < totalPages - 1) {
      onPageChange(currentPage + 1);
    }
  };

  const handlePageInput = (e) => {
    const pageNum = parseInt(e.target.value) - 1;
    if (pageNum >= 0 && pageNum < totalPages) {
      onPageChange(pageNum);
    }
  };

  return (
    <div className="toolbar">
      <div className="toolbar-section">
        <h3 className="filename">{filename}</h3>
      </div>

      <div className="toolbar-section page-controls">
        <button
          onClick={handlePrevPage}
          disabled={currentPage === 0}
          className="nav-button"
        >
          ← Previous
        </button>

        <div className="page-info">
          <input
            type="number"
            min="1"
            max={totalPages}
            value={currentPage + 1}
            onChange={handlePageInput}
            className="page-input"
          />
          <span>of {totalPages}</span>
        </div>

        <button
          onClick={handleNextPage}
          disabled={currentPage === totalPages - 1}
          className="nav-button"
        >
          Next →
        </button>
      </div>

      <div className="toolbar-section">
        {isAnalyzing && (
          <div className="analyzing-indicator">
            <div className="spinner"></div>
            Analyzing...
          </div>
        )}
      </div>
    </div>
  );
}

export default Toolbar;
