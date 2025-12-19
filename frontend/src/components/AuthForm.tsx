import React, { useState } from 'react';
import { LoginData, RegisterData } from '../types/auth';

interface Props {
  onLogin: (data: LoginData) => Promise<void>;
  onRegister: (data: RegisterData) => Promise<void>;
  loading: boolean;
  error: string | null;
}

export const AuthForm: React.FC<Props> = ({ onLogin, onRegister, loading, error }) => {
  const [isLogin, setIsLogin] = useState(true);
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    confirmPassword: '',
    username: '',
    organization: 'business' as 'business' | 'enterprise'
  });

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!isLogin) {
      if (formData.password !== formData.confirmPassword) {
        return;
      }
    }

    if (isLogin) {
      await onLogin({ 
        email: formData.email, 
        password: formData.password 
      });
    } else {
      await onRegister({ 
        username: formData.username,
        email: formData.email, 
        password: formData.password,
        organization: formData.organization
      });
    }
  };

  const inputStyle = {
    width: '100%',
    padding: '14px 18px',
    border: '2px solid #e2e8f0',
    borderRadius: '12px',
    fontSize: '16px',
    transition: 'all 0.3s ease',
    outline: 'none',
    fontFamily: 'inherit',
    background: 'rgba(255, 255, 255, 0.9)',
    backdropFilter: 'blur(10px)'
  };

  const inputFocusStyle = {
    borderColor: '#667eea',
    boxShadow: '0 0 0 4px rgba(102, 126, 234, 0.1)',
    background: 'white'
  };

  return (
    <div style={{ 
      maxWidth: 480, 
      margin: '2rem auto', 
      padding: '3rem', 
      background: 'rgba(255, 255, 255, 0.95)',
      backdropFilter: 'blur(20px)',
      borderRadius: '24px',
      boxShadow: '0 25px 50px rgba(0, 0, 0, 0.15), 0 0 0 1px rgba(255, 255, 255, 0.1)',
      border: '1px solid rgba(255, 255, 255, 0.2)',
      position: 'relative'
    }}>
      {/* Decorative background elements */}
      <div style={{
        position: 'absolute',
        top: '-50px',
        right: '-50px',
        width: '100px',
        height: '100px',
        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        borderRadius: '50%',
        opacity: 0.1,
        zIndex: -1
      }} />
      <div style={{
        position: 'absolute',
        bottom: '-30px',
        left: '-30px',
        width: '80px',
        height: '80px',
        background: 'linear-gradient(135deg, #764ba2 0%, #667eea 100%)',
        borderRadius: '50%',
        opacity: 0.1,
        zIndex: -1
      }} />

      <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
        <div style={{
          fontSize: '48px',
          marginBottom: '1rem',
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          WebkitBackgroundClip: 'text',
          WebkitTextFillColor: 'transparent',
          filter: 'drop-shadow(0 2px 4px rgba(0,0,0,0.1))'
        }}>
          🎓
        </div>
        <h2 style={{ 
          margin: '0 0 0.75rem 0', 
          fontSize: '32px', 
          fontWeight: '800',
          color: '#1a202c',
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          WebkitBackgroundClip: 'text',
          WebkitTextFillColor: 'transparent'
        }}>
          {isLogin ? 'Welcome Back!' : 'Join Academia'}
        </h2>
        <p style={{ 
          margin: 0, 
          color: '#718096', 
          fontSize: '18px',
          fontWeight: '500'
        }}>
          {isLogin ? 'Continue to your secure dashboard' : 'Start your academic validation journey'}
        </p>
      </div>
      
      {error && (
        <div style={{ 
          background: 'linear-gradient(135deg, #fed7d7 0%, #feb2b2 100%)', 
          color: '#c53030', 
          padding: '16px 20px', 
          borderRadius: '12px', 
          marginBottom: '2rem',
          border: '2px solid #fed7d7',
          fontSize: '14px',
          fontWeight: '600',
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem',
          boxShadow: '0 4px 12px rgba(197, 48, 48, 0.2)'
        }}>
          <span style={{ fontSize: '18px' }}>⚠️</span>
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
        {!isLogin && (
          <>
            <div>
              <label style={{ 
                display: 'block', 
                marginBottom: '8px', 
                fontSize: '14px', 
                fontWeight: '700',
                color: '#2d3748',
                textTransform: 'uppercase',
                letterSpacing: '0.05em'
              }}>
                🏢 Organization Type
              </label>
              <select
                name="organization"
                value={formData.organization}
                onChange={handleInputChange}
                required
                style={{
                  ...inputStyle,
                  cursor: 'pointer',
                  backgroundImage: 'url("data:image/svg+xml;charset=UTF-8,%3csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 24 24\' fill=\'none\' stroke=\'%23667eea\' stroke-width=\'2\' stroke-linecap=\'round\' stroke-linejoin=\'round\'%3e%3cpolyline points=\'6,9 12,15 18,9\'%3e%3c/polyline%3e%3c/svg%3e")',
                  backgroundRepeat: 'no-repeat',
                  backgroundPosition: 'right 1rem center',
                  backgroundSize: '16px',
                  paddingRight: '3rem',
                  appearance: 'none'
                }}
              >
                <option value="business">🏢 Business Organization</option>
                <option value="enterprise">🏛️ Enterprise Institution</option>
              </select>
            </div>

            <div>
              <label style={{ 
                display: 'block', 
                marginBottom: '8px', 
                fontSize: '14px', 
                fontWeight: '700',
                color: '#2d3748',
                textTransform: 'uppercase',
                letterSpacing: '0.05em'
              }}>
                👤 Username
              </label>
              <input
                type="text"
                name="username"
                value={formData.username}
                onChange={handleInputChange}
                required
                placeholder="Choose a unique username"
                style={inputStyle}
              />
            </div>
          </>
        )}

        <div>
          <label style={{ 
            display: 'block', 
            marginBottom: '8px', 
            fontSize: '14px', 
            fontWeight: '700',
            color: '#2d3748',
            textTransform: 'uppercase',
            letterSpacing: '0.05em'
          }}>
            📧 Email Address
          </label>
          <input
            type="email"
            name="email"
            value={formData.email}
            onChange={handleInputChange}
            required
            placeholder="Enter your email address"
            style={inputStyle}
          />
        </div>

        <div>
          <label style={{ 
            display: 'block', 
            marginBottom: '8px', 
            fontSize: '14px', 
            fontWeight: '700',
            color: '#2d3748',
            textTransform: 'uppercase',
            letterSpacing: '0.05em'
          }}>
            🔒 Password
          </label>
          <input
            type="password"
            name="password"
            value={formData.password}
            onChange={handleInputChange}
            required
            placeholder="Enter your password"
            style={inputStyle}
          />
        </div>

        {!isLogin && (
          <div>
            <label style={{ 
              display: 'block', 
              marginBottom: '8px', 
              fontSize: '14px', 
              fontWeight: '700',
              color: '#2d3748',
              textTransform: 'uppercase',
              letterSpacing: '0.05em'
            }}>
              🔐 Confirm Password
            </label>
            <input
              type="password"
              name="confirmPassword"
              value={formData.confirmPassword}
              onChange={handleInputChange}
              required
              placeholder="Confirm your password"
              style={{
                ...inputStyle,
                borderColor: !isLogin && formData.confirmPassword && formData.password !== formData.confirmPassword ? '#e53e3e' : '#e2e8f0'
              }}
            />
            {!isLogin && formData.confirmPassword && formData.password !== formData.confirmPassword && (
              <div style={{ 
                color: '#e53e3e', 
                fontSize: '12px', 
                margin: '8px 0 0 0',
                display: 'flex',
                alignItems: 'center',
                gap: '0.25rem',
                fontWeight: '600'
              }}>
                <span>❌</span>
                Passwords do not match
              </div>
            )}
          </div>
        )}

        <button 
          type="submit" 
          disabled={loading || (!isLogin && formData.password !== formData.confirmPassword)}
          style={{ 
            width: '100%', 
            padding: '16px 24px', 
            background: loading || (!isLogin && formData.password !== formData.confirmPassword) 
              ? 'linear-gradient(135deg, #a0aec0 0%, #718096 100%)' 
              : 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            color: 'white', 
            border: 'none', 
            borderRadius: '12px',
            fontSize: '18px',
            fontWeight: '700',
            cursor: loading || (!isLogin && formData.password !== formData.confirmPassword) ? 'not-allowed' : 'pointer',
            transition: 'all 0.3s ease',
            boxShadow: loading || (!isLogin && formData.password !== formData.confirmPassword)
              ? 'none' 
              : '0 8px 25px rgba(102, 126, 234, 0.4)',
            transform: loading ? 'none' : 'translateY(0)',
            marginTop: '1rem',
            textTransform: 'uppercase',
            letterSpacing: '0.05em'
          }}
          onMouseOver={(e) => {
            if (!loading && (isLogin || formData.password === formData.confirmPassword)) {
              e.currentTarget.style.transform = 'translateY(-2px)';
              e.currentTarget.style.boxShadow = '0 12px 35px rgba(102, 126, 234, 0.5)';
            }
          }}
          onMouseOut={(e) => {
            if (!loading) {
              e.currentTarget.style.transform = 'translateY(0)';
              e.currentTarget.style.boxShadow = '0 8px 25px rgba(102, 126, 234, 0.4)';
            }
          }}
        >
          {loading ? (
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.75rem' }}>
              <div style={{ 
                width: '24px', 
                height: '24px', 
                border: '3px solid rgba(255, 255, 255, 0.3)',
                borderTop: '3px solid white',
                borderRadius: '50%',
                animation: 'spin 1s linear infinite'
              }} />
              <span>{isLogin ? 'Signing In...' : 'Creating Account...'}</span>
            </div>
          ) : (
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem' }}>
              <span>{isLogin ? '🚀' : '✨'}</span>
              <span>{isLogin ? 'Sign In' : 'Create Account'}</span>
            </div>
          )}
        </button>
      </form>

      <div style={{ marginTop: '2rem', textAlign: 'center' }}>
        <div style={{
          height: '1px',
          background: 'linear-gradient(90deg, transparent, #e2e8f0, transparent)',
          margin: '1.5rem 0'
        }} />
        
        <button
          type="button"
          onClick={() => {
            setIsLogin(!isLogin);
            setFormData({
              email: '',
              password: '',
              confirmPassword: '',
              username: '',
              organization: 'business'
            });
          }}
          style={{ 
            background: 'linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%)', 
            border: '2px solid rgba(102, 126, 234, 0.2)', 
            color: '#667eea', 
            cursor: 'pointer', 
            fontSize: '14px',
            fontWeight: '600',
            padding: '12px 24px',
            borderRadius: '12px',
            transition: 'all 0.3s ease',
            textTransform: 'uppercase',
            letterSpacing: '0.05em',
            backdropFilter: 'blur(10px)'
          }}
          onMouseOver={(e) => {
            e.currentTarget.style.background = 'linear-gradient(135deg, rgba(102, 126, 234, 0.2) 0%, rgba(118, 75, 162, 0.2) 100%)';
            e.currentTarget.style.borderColor = 'rgba(102, 126, 234, 0.4)';
            e.currentTarget.style.transform = 'translateY(-2px)';
          }}
          onMouseOut={(e) => {
            e.currentTarget.style.background = 'linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%)';
            e.currentTarget.style.borderColor = 'rgba(102, 126, 234, 0.2)';
            e.currentTarget.style.transform = 'translateY(0)';
          }}
        >
          {isLogin ? "🆕 Don't have an account? Sign up" : "🔄 Already have an account? Sign in"}
        </button>
      </div>

      <style>
        {`
          @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
          }
          
          input:focus, select:focus {
            border-color: #667eea !important;
            box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.1) !important;
            background: white !important;
          }
        `}
      </style>
    </div>
  );
};