import React, { useEffect, useState } from 'react';
import { Certificate } from '../types';

type Props = { 
  apiBase: string;
  userToken: string | null;
  refreshTrigger?: number;
  onAuthError?: () => void;
};

export const CertificatesList: React.FC<Props> = ({ apiBase, userToken, refreshTrigger, onAuthError }) => {
  const [items, setItems] = useState<Certificate[]>([]);
  const [loading, setLoading] = useState(false);
  const [selectedCert, setSelectedCert] = useState<Certificate | null>(null);

  useEffect(() => {
    const load = async () => {
      if (!userToken) return;
      setLoading(true);
      // Clear previous data when loading new user's certificates
      setItems([]);
      setSelectedCert(null);
      
      try {
        const res = await fetch(`${apiBase}/api/v1/certificates?limit=25`, {
          headers: {
            'Authorization': `Bearer ${userToken}`
          }
        });
        
        if (res.status === 401) {
          if (onAuthError) {
            onAuthError();
          }
          return;
        }
        
        const data = await res.json();
        setItems(data);
      } catch (error) {
        console.error('Failed to load certificates:', error);
        setItems([]); // Ensure empty state on error
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [apiBase, userToken, refreshTrigger]);

  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'verified': return { bg: '#dcfce7', text: '#166534', icon: '✅', label: 'Legal Document' };
      case 'processing': return { bg: '#fef3c7', text: '#92400e', icon: '⏳', label: 'Processing' };
      case 'failed': return { bg: '#fee2e2', text: '#991b1b', icon: '❌', label: 'Illegal Document' };
      case 'queued': return { bg: '#e0e7ff', text: '#3730a3', icon: '📋', label: 'Queued' };
      default: return { bg: '#f3f4f6', text: '#374151', icon: '📄', label: 'Unknown' };
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const parseValidationResult = (ocrText: string) => {
    try {
      const parsed = JSON.parse(ocrText);
      
      // Check if it's our new field validation format
      if (parsed.certificate_validation) {
        return {
          isFieldValidation: true,
          status: parsed.certificate_validation.validation_status,
          confidence: parsed.certificate_validation.confidence_score,
          recommendation: parsed.certificate_validation.overall_recommendation,
          extractedFields: parsed.extracted_fields || {},
          validationDetails: parsed.validation_details || {},
          rawText: parsed.extracted_fields ? null : parsed.raw_text
        };
      }
      
      // Legacy OCR format
      return {
        isFieldValidation: false,
        rawText: parsed.raw_text || ocrText,
        tamperScore: parsed.tamper_score
      };
    } catch {
      return {
        isFieldValidation: false,
        rawText: ocrText
      };
    }
  };

  return (
    <div style={{
      background: 'white',
      borderRadius: '16px',
      padding: '2rem',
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
          <span style={{ fontSize: '28px' }}>🏆</span>
          Your Certificates
        </h2>
        <p style={{ 
          margin: 0, 
          color: '#6b7280', 
          fontSize: '16px' 
        }}>
          Track the verification status of your uploaded certificates
        </p>
      </div>

      {loading && (
        <div style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          padding: '3rem',
          color: '#6b7280'
        }}>
          <div style={{ 
            width: '32px', 
            height: '32px', 
            border: '3px solid #e5e7eb',
            borderTop: '3px solid #007bff',
            borderRadius: '50%',
            animation: 'spin 1s linear infinite',
            marginRight: '12px'
          }} />
          Loading certificates...
        </div>
      )}

      {!loading && items.length === 0 && (
        <div style={{
          textAlign: 'center',
          padding: '3rem',
          color: '#6b7280'
        }}>
          <div style={{ fontSize: '64px', marginBottom: '1rem' }}>📂</div>
          <h3 style={{ margin: '0 0 0.5rem 0', fontSize: '18px', fontWeight: '600' }}>
            No certificates yet
          </h3>
          <p style={{ margin: 0, fontSize: '14px' }}>
            Upload your first certificate to get started with verification
          </p>
        </div>
      )}

      {!loading && items.length > 0 && (
        <div style={{ display: 'grid', gap: '1rem' }}>
          {items.map(cert => {
            // Enhanced status determination - check validation result when available
            let enhancedStatus = cert.status;
            if (cert.ocr_text) {
              try {
                const validation = parseValidationResult(cert.ocr_text);
                if (validation.isFieldValidation) {
                  // Use the actual validation result instead of database status
                  const isValid = validation.recommendation === 'ACCEPT' || validation.status === 'legal document';
                  enhancedStatus = isValid ? 'verified' : 'failed';
                }
              } catch (e) {
                // Keep original status if parsing fails
              }
            }
            
            const statusStyle = getStatusColor(enhancedStatus);
            return (
              <div
                key={cert.id}
                style={{
                  border: '1px solid #e5e7eb',
                  borderRadius: '12px',
                  padding: '1.5rem',
                  background: '#fafafa',
                  transition: 'all 0.2s ease',
                  cursor: 'pointer',
                  transform: selectedCert?.id === cert.id ? 'scale(1.02)' : 'scale(1)',
                  boxShadow: selectedCert?.id === cert.id 
                    ? '0 8px 25px rgba(0, 123, 255, 0.15)' 
                    : '0 2px 4px rgba(0, 0, 0, 0.05)'
                }}
                onClick={() => setSelectedCert(selectedCert?.id === cert.id ? null : cert)}
              >
                <div style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'flex-start',
                  marginBottom: '1rem'
                }}>
                  <div style={{ flex: 1 }}>
                    <div style={{
                      fontSize: '16px',
                      fontWeight: '600',
                      color: '#1f2937',
                      marginBottom: '0.25rem',
                      fontFamily: 'monospace'
                    }}>
                      {cert.id.slice(0, 8)}...{cert.id.slice(-8)}
                    </div>
                    <div style={{
                      fontSize: '14px',
                      color: '#6b7280'
                    }}>
                      Uploaded {formatDate(cert.created_at)}
                    </div>
                  </div>
                  <div style={{
                    background: statusStyle.bg,
                    color: statusStyle.text,
                    padding: '0.5rem 1rem',
                    borderRadius: '20px',
                    fontSize: '14px',
                    fontWeight: '600',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.25rem'
                  }}>
                    <span>{statusStyle.icon}</span>
                    {statusStyle.label}
                  </div>
                </div>

                <div style={{
                  display: 'grid',
                  gridTemplateColumns: 'auto 1fr',
                  gap: '0.5rem 1rem',
                  fontSize: '14px',
                  marginBottom: '1rem'
                }}>
                  <div style={{ color: '#6b7280', fontWeight: '600' }}>Hash:</div>
                  <div style={{ 
                    fontFamily: 'monospace', 
                    color: '#374151',
                    wordBreak: 'break-all'
                  }}>
                    {cert.file_hash}
                  </div>
                  
                  {cert.blockchain_tx && (
                    <>
                      <div style={{ color: '#6b7280', fontWeight: '600' }}>Blockchain:</div>
                      <div style={{ 
                        fontFamily: 'monospace', 
                        color: '#10b981',
                        wordBreak: 'break-all'
                      }}>
                        {cert.blockchain_tx}
                      </div>
                    </>
                  )}
                </div>

                {cert.ocr_text && (
                  <div style={{
                    background: 'white',
                    border: '1px solid #e5e7eb',
                    borderRadius: '8px',
                    padding: '1rem',
                    marginTop: '1rem'
                  }}>
                    {(() => {
                      const validation = parseValidationResult(cert.ocr_text);
                      
                      if (validation.isFieldValidation) {
                        return (
                          <div>
                            <div style={{
                              fontSize: '12px',
                              fontWeight: '600',
                              color: '#6b7280',
                              marginBottom: '1rem',
                              textTransform: 'uppercase',
                              letterSpacing: '0.05em'
                            }}>
                              🔍 Validation Result
                            </div>

                            {/* Validation Status */}
                            <div style={{ marginBottom: '1rem' }}>
                              <div style={{
                                display: 'inline-block',
                                background: (validation.status === 'legal document' || validation.recommendation === 'ACCEPT') ? '#dcfce7' : '#fee2e2',
                                color: (validation.status === 'legal document' || validation.recommendation === 'ACCEPT') ? '#166534' : '#991b1b',
                                padding: '0.5rem 1rem',
                                borderRadius: '8px',
                                fontSize: '14px',
                                fontWeight: '700',
                                textTransform: 'uppercase'
                              }}>
                                {(validation.status === 'legal document' || validation.recommendation === 'ACCEPT') ? '✅ LEGAL DOCUMENT' : '❌ ILLEGAL DOCUMENT'}
                              </div>
                              <div style={{
                                fontSize: '12px',
                                color: '#6b7280',
                                marginTop: '0.5rem'
                              }}>
                                Confidence: {(validation.confidence * 100).toFixed(1)}% • Recommendation: {validation.recommendation}
                              </div>
                            </div>

                            {/* Extracted Fields */}
                            {validation.extractedFields && Object.keys(validation.extractedFields).length > 0 && (
                              <div style={{ marginBottom: '1rem' }}>
                                <div style={{
                                  fontSize: '12px',
                                  fontWeight: '600',
                                  color: '#6b7280',
                                  marginBottom: '0.5rem',
                                  textTransform: 'uppercase'
                                }}>
                                  📋 Extracted Information
                                </div>
                                <div style={{
                                  display: 'grid',
                                  gridTemplateColumns: '1fr 1fr',
                                  gap: '0.5rem',
                                  fontSize: '13px'
                                }}>
                                  {validation.extractedFields.roll_number && (
                                    <>
                                      <div style={{ color: '#6b7280', fontWeight: '600' }}>Roll Number:</div>
                                      <div style={{ color: '#374151', fontFamily: 'monospace' }}>
                                        {validation.extractedFields.roll_number}
                                      </div>
                                    </>
                                  )}
                                  {validation.extractedFields.date_of_birth && (
                                    <>
                                      <div style={{ color: '#6b7280', fontWeight: '600' }}>Date of Birth:</div>
                                      <div style={{ color: '#374151' }}>
                                        {validation.extractedFields.date_of_birth}
                                      </div>
                                    </>
                                  )}
                                  {validation.extractedFields.graduation_year && (
                                    <>
                                      <div style={{ color: '#6b7280', fontWeight: '600' }}>Year:</div>
                                      <div style={{ color: '#374151' }}>
                                        {validation.extractedFields.graduation_year}
                                      </div>
                                    </>
                                  )}
                                  {validation.extractedFields.student_name && (
                                    <>
                                      <div style={{ color: '#6b7280', fontWeight: '600' }}>Student Name:</div>
                                      <div style={{ color: '#374151' }}>
                                        {validation.extractedFields.student_name}
                                      </div>
                                    </>
                                  )}
                                  {validation.extractedFields.institution_name && (
                                    <>
                                      <div style={{ color: '#6b7280', fontWeight: '600' }}>Institution:</div>
                                      <div style={{ color: '#374151' }}>
                                        {validation.extractedFields.institution_name}
                                      </div>
                                    </>
                                  )}
                                </div>
                              </div>
                            )}

                            {/* Validation Details */}
                            {selectedCert?.id === cert.id && validation.validationDetails && (
                              <div style={{
                                borderTop: '1px solid #e5e7eb',
                                paddingTop: '1rem',
                                fontSize: '12px'
                              }}>
                                <div style={{
                                  color: '#6b7280',
                                  fontWeight: '600',
                                  marginBottom: '0.5rem',
                                  textTransform: 'uppercase'
                                }}>
                                  🌐 Database Validation
                                </div>
                                {validation.validationDetails.databases_checked && (
                                  <div style={{ color: '#374151', marginBottom: '0.5rem' }}>
                                    Checked: {validation.validationDetails.databases_checked.join(', ')}
                                  </div>
                                )}
                                {validation.validationDetails.errors && validation.validationDetails.errors.length > 0 && (
                                  <div>
                                    <div style={{ color: '#991b1b', fontWeight: '600' }}>Issues Found:</div>
                                    {validation.validationDetails.errors.map((error: string, index: number) => (
                                      <div key={index} style={{ color: '#991b1b', marginLeft: '1rem' }}>
                                        • {error}
                                      </div>
                                    ))}
                                  </div>
                                )}
                              </div>
                            )}
                          </div>
                        );
                      } else {
                        // Legacy OCR display
                        const displayText = selectedCert?.id === cert.id 
                          ? (validation.rawText || cert.ocr_text)
                          : (validation.rawText && validation.rawText.length > 150 
                              ? validation.rawText.slice(0, 150) + '...'
                              : validation.rawText || cert.ocr_text);
                              
                        return (
                          <div>
                            <div style={{
                              fontSize: '12px',
                              fontWeight: '600',
                              color: '#6b7280',
                              marginBottom: '0.5rem',
                              textTransform: 'uppercase',
                              letterSpacing: '0.05em'
                            }}>
                              🔍 Extracted Text
                            </div>
                            <div style={{
                              fontSize: '14px',
                              lineHeight: '1.5',
                              color: '#374151',
                              whiteSpace: 'pre-wrap'
                            }}>
                              {displayText}
                            </div>
                          </div>
                        );
                      }
                    })()}

                    {cert.ocr_text.length > 150 && (
                      <button
                        style={{
                          background: 'none',
                          border: 'none',
                          color: '#007bff',
                          fontSize: '12px',
                          fontWeight: '600',
                          cursor: 'pointer',
                          marginTop: '0.5rem',
                          padding: 0
                        }}
                        onClick={(e) => {
                          e.stopPropagation();
                          setSelectedCert(selectedCert?.id === cert.id ? null : cert);
                        }}
                      >
                        {selectedCert?.id === cert.id ? 'Show less' : 'Show more details'}
                      </button>
                    )}
                  </div>
                )}
              </div>
            );
          })}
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
