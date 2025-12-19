import React, { useEffect, useState } from 'react';
import { UploadForm } from '../components/UploadForm';
import { CertificatesList } from '../components/CertificatesList';
import { AuthForm } from '../components/AuthForm';
import { useAuth } from '../contexts/AuthContext';
import { RegisterData } from '../types/auth';

const API_BASE = (import.meta as any).env.VITE_API_BASE || 'http://localhost:8000';

export default function App() {
  const [loading, setLoading] = useState(false);
  const [authError, setAuthError] = useState<string | null>(null);
  const [refreshTrigger, setRefreshTrigger] = useState(0);
  const { user, token, login, logout } = useAuth();

  // Reset trigger when user changes to ensure fresh data
  useEffect(() => {
    if (user) {
      setRefreshTrigger(prev => prev + 1);
    }
  }, [user?.id]); // Trigger when user ID changes

  const handleLogout = () => {
    // Clear all local state
    setAuthError(null);
    setRefreshTrigger(0);
    
    // Call the context logout
    logout();
  };

  const handleUploadSuccess = () => {
    setRefreshTrigger(prev => prev + 1);
  };

  const handleAuth = async (data: { email: string; password: string }) => {
    setLoading(true);
    setAuthError(null);
    
    try {
      await login(data.email, data.password);
    } catch (error) {
      setAuthError(error instanceof Error ? error.message : 'Authentication failed');
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async (data: RegisterData) => {
    setLoading(true);
    setAuthError(null);
    
    try {
      const response = await fetch(`${API_BASE}/api/v1/auth/register`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
      });
      
      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Registration failed');
      }
      
      // After successful registration, login
      await login(data.email, data.password);
    } catch (error) {
      setAuthError(error instanceof Error ? error.message : 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  // Show auth form if not logged in
  if (!user) {
    return (
      <div style={{
        minHeight: '100vh',
        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        display: 'flex',
        flexDirection: 'column',
        fontFamily: 'system-ui'
      }}>
        <header style={{ 
          padding: '2rem', 
          textAlign: 'center',
          color: 'white'
        }}>
          <h1 style={{
            margin: '0 0 0.5rem 0',
            fontSize: '48px',
            fontWeight: '800',
            textShadow: '0 2px 4px rgba(0,0,0,0.3)'
          }}>
            🎓 Authenticity Validator for Academia
          </h1>
          <p style={{
            margin: 0,
            fontSize: '20px',
            opacity: 0.9,
            textShadow: '0 1px 2px rgba(0,0,0,0.3)'
          }}>
            Secure certificate verification using OCR and blockchain technology
          </p>
        </header>
        
        <main style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <AuthForm 
            onLogin={handleAuth}
            onRegister={handleRegister}
            loading={loading}
            error={authError}
          />
        </main>
      </div>
    );
  }

  return (
    <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)',
      fontFamily: 'system-ui'
    }}>
      <header style={{ 
        padding: '2rem', 
        background: 'rgba(255, 255, 255, 0.95)',
        backdropFilter: 'blur(10px)',
        borderBottom: '1px solid rgba(255, 255, 255, 0.2)',
        boxShadow: '0 4px 6px rgba(0, 0, 0, 0.05)',
        display: 'flex', 
        justifyContent: 'space-between', 
        alignItems: 'center',
        position: 'sticky',
        top: 0,
        zIndex: 100
      }}>
        <div>
          <h1 style={{
            margin: '0 0 0.5rem 0',
            fontSize: '32px',
            fontWeight: '800',
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            WebkitBackgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}>
            🎓 Authenticity Validator
          </h1>
          <p style={{ 
            margin: '0 0 0.25rem 0', 
            color: '#6b7280', 
            fontSize: '16px' 
          }}>
            Secure certificate verification platform
          </p>
          <p style={{ 
            margin: 0, 
            fontSize: '14px',
            color: '#10b981',
            fontWeight: '600',
            display: 'flex',
            alignItems: 'center',
            gap: '0.25rem'
          }}>
            <span>👋</span> Welcome, {user.username} ({user.email}) - {user.organization}
          </p>
        </div>
        <button 
          onClick={handleLogout}
          style={{ 
            padding: '12px 20px', 
            background: 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)',
            color: 'white', 
            border: 'none', 
            borderRadius: '8px', 
            cursor: 'pointer',
            fontSize: '14px',
            fontWeight: '600',
            boxShadow: '0 4px 12px rgba(239, 68, 68, 0.3)',
            transition: 'all 0.2s ease',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}
          onMouseOver={(e) => {
            e.currentTarget.style.transform = 'translateY(-2px)';
            e.currentTarget.style.boxShadow = '0 8px 25px rgba(239, 68, 68, 0.4)';
          }}
          onMouseOut={(e) => {
            e.currentTarget.style.transform = 'translateY(0)';
            e.currentTarget.style.boxShadow = '0 4px 12px rgba(239, 68, 68, 0.3)';
          }}
        >
          <span>🚪</span>
          Logout
        </button>
      </header>

      <main style={{ 
        padding: '2rem',
        maxWidth: '1200px',
        margin: '0 auto'
      }}>
        <UploadForm 
          apiBase={API_BASE} 
          userToken={token}
          onUploadSuccess={handleUploadSuccess}
          onAuthError={handleLogout}
        />
        <CertificatesList 
          apiBase={API_BASE} 
          userToken={token}
          refreshTrigger={refreshTrigger}
          onAuthError={handleLogout}
        />
      </main>
    </div>
  );
}
