import React from 'react';
import { createRoot } from 'react-dom/client';
import App from './pages/App';
import { AuthProvider } from './contexts/AuthContext';

createRoot(document.getElementById('root')!).render(
  <AuthProvider>
    <App />
  </AuthProvider>
);
