import React, { useState, useRef } from 'react';

type Props = { 
  apiBase: string;
  userToken: string | null;
  onUploadSuccess?: () => void;
  onAuthError?: () => void;
};

export const UploadForm: React.FC<Props> = ({ apiBase, userToken, onUploadSuccess, onAuthError }) => {
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file || !userToken) return;
    setLoading(true);
    setResult(null);
    try {
      const fd = new FormData();
      fd.append('file', file);
      fd.append('metadata', JSON.stringify({ organization_id: null, uploader_user_id: null }));
      const res = await fetch(`${apiBase}/api/v1/certificates/upload`, { 
        method: 'POST', 
        headers: {
          'Authorization': `Bearer ${userToken}`
        },
        body: fd 
      });
      
      if (res.status === 401) {
        setResult({ error: 'Session expired. Please log in again.' });
        if (onAuthError) {
          onAuthError();
        }
        return;
      }
      
      const data = await res.json();
      setResult(data);
      if (res.ok && onUploadSuccess) {
        onUploadSuccess();
        // Reset form
        setFile(null);
        if (fileInputRef.current) {
          fileInputRef.current.value = '';
        }
      }
    } catch (error) {
      setResult({ error: 'Upload failed. Please try again.' });
    } finally {
      setLoading(false);
    }
  };

  const handleFileSelect = (selectedFile: File) => {
    if (selectedFile && (selectedFile.type === 'application/pdf' || selectedFile.type.startsWith('image/'))) {
      setFile(selectedFile);
      setResult(null);
    } else {
      setResult({ error: 'Please select a PDF file or image (JPG, PNG).' });
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile) {
      handleFileSelect(droppedFile);
    }
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(true);
  };

  const handleDragLeave = () => {
    setDragOver(false);
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <div style={{
      background: 'white',
      borderRadius: '16px',
      padding: '2rem',
      marginBottom: '2rem',
      boxShadow: '0 4px 6px rgba(0, 0, 0, 0.05), 0 1px 3px rgba(0, 0, 0, 0.1)',
      border: '1px solid #f0f0f0'
    }}>
      <div style={{ marginBottom: '1.5rem' }}>
        <h2 style={{ 
          margin: '0 0 0.5rem 0', 
          fontSize: '24px', 
          fontWeight: '700',
          color: '#1a1a1a',
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem'
        }}>
          <span style={{ fontSize: '28px' }}>📄</span>
          Upload Certificate
        </h2>
        <p style={{ 
          margin: 0, 
          color: '#6b7280', 
          fontSize: '16px' 
        }}>
          Upload your academic certificates for verification using our OCR and blockchain technology
        </p>
      </div>

      <form onSubmit={onSubmit}>
        <div
          style={{
            border: `2px dashed ${dragOver ? '#007bff' : file ? '#10b981' : '#d1d5db'}`,
            borderRadius: '12px',
            padding: '2rem',
            textAlign: 'center',
            background: dragOver ? '#f0f8ff' : file ? '#f0fdf4' : '#fafafa',
            transition: 'all 0.3s ease',
            cursor: 'pointer',
            marginBottom: '1.5rem'
          }}
          onDrop={handleDrop}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onClick={() => fileInputRef.current?.click()}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.jpg,.jpeg,.png"
            onChange={e => handleFileSelect(e.target.files?.[0] as File)}
            style={{ display: 'none' }}
          />
          
          {file ? (
            <div style={{ color: '#10b981' }}>
              <div style={{ fontSize: '48px', marginBottom: '0.5rem' }}>✅</div>
              <div style={{ fontSize: '18px', fontWeight: '600', marginBottom: '0.25rem' }}>
                {file.name}
              </div>
              <div style={{ fontSize: '14px', color: '#6b7280' }}>
                {formatFileSize(file.size)} • Click to change file
              </div>
            </div>
          ) : (
            <div style={{ color: '#6b7280' }}>
              <div style={{ fontSize: '48px', marginBottom: '0.5rem' }}>
                {dragOver ? '📁' : '📋'}
              </div>
              <div style={{ fontSize: '18px', fontWeight: '600', marginBottom: '0.25rem' }}>
                {dragOver ? 'Drop your file here' : 'Choose a file or drag it here'}
              </div>
              <div style={{ fontSize: '14px' }}>
                Supports PDF, JPG, PNG files up to 10MB
              </div>
            </div>
          )}
        </div>

        <button 
          type="submit" 
          disabled={loading || !file || !userToken}
          style={{
            width: '100%',
            padding: '16px',
            background: loading || !file || !userToken 
              ? '#9ca3af' 
              : 'linear-gradient(135deg, #007bff 0%, #0056b3 100%)',
            color: 'white',
            border: 'none',
            borderRadius: '8px',
            fontSize: '16px',
            fontWeight: '600',
            cursor: loading || !file || !userToken ? 'not-allowed' : 'pointer',
            transition: 'all 0.3s ease',
            boxShadow: loading || !file || !userToken 
              ? 'none' 
              : '0 4px 12px rgba(0, 123, 255, 0.3)',
            transform: loading ? 'scale(0.98)' : 'scale(1)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: '8px'
          }}
        >
          {loading ? (
            <>
              <div style={{ 
                width: '20px', 
                height: '20px', 
                border: '2px solid #ffffff40',
                borderTop: '2px solid white',
                borderRadius: '50%',
                animation: 'spin 1s linear infinite'
              }} />
              Uploading & Processing...
            </>
          ) : (
            <>
              <span>🚀</span>
              Upload & Verify Certificate
            </>
          )}
        </button>
      </form>

      {result && (
        <div style={{
          marginTop: '1.5rem',
          padding: '1rem',
          borderRadius: '8px',
          background: result.error ? '#fef2f2' : '#f0fdf4',
          border: `1px solid ${result.error ? '#fecaca' : '#bbf7d0'}`
        }}>
          {result.error ? (
            <div style={{ color: '#dc2626', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <span>❌</span>
              <strong>Error:</strong> {result.error}
            </div>
          ) : (
            <div style={{ color: '#059669' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
                <span>✅</span>
                <strong>Upload Successful!</strong>
              </div>
              <div style={{ fontSize: '14px', color: '#6b7280' }}>
                Certificate ID: {result.id}<br/>
                Status: {result.status}<br/>
                File Hash: {result.file_hash}
              </div>
            </div>
          )}
        </div>
      )}

      <style>
        {`
          @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
          }
        `}
      </style>
    </div>
  );
};
