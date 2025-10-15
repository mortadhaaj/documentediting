import React, { useState } from 'react';
import './App.css';
import FileUpload from './components/FileUpload';
import PDFViewer from './components/PDFViewer';
import Toolbar from './components/Toolbar';

function App() {
  const [uploadedFile, setUploadedFile] = useState(null);
  const [metadata, setMetadata] = useState(null);
  const [currentPage, setCurrentPage] = useState(0);
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  const handleFileUpload = (filename, fileMetadata) => {
    setUploadedFile(filename);
    setMetadata(fileMetadata);
    setCurrentPage(0);
  };

  const handlePageChange = (pageNum) => {
    setCurrentPage(pageNum);
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>PDF Expert</h1>
        <p>OCR-Enabled PDF Editor</p>
      </header>

      <main className="App-main">
        {!uploadedFile ? (
          <FileUpload onUploadSuccess={handleFileUpload} />
        ) : (
          <>
            <Toolbar
              filename={uploadedFile}
              currentPage={currentPage}
              totalPages={metadata?.page_count || 0}
              onPageChange={handlePageChange}
              isAnalyzing={isAnalyzing}
            />
            <PDFViewer
              filename={uploadedFile}
              currentPage={currentPage}
              metadata={metadata}
              setIsAnalyzing={setIsAnalyzing}
            />
          </>
        )}
      </main>
    </div>
  );
}

export default App;
