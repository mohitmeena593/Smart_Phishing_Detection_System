import React from 'react';
import { Lock } from 'lucide-react';

interface Props {
  verifiedConnection: boolean;
}

export const CyberFooter: React.FC<Props> = ({ verifiedConnection }) => {
  return (
    <footer className="cyber-footer">
      <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
        {verifiedConnection && (
          <span title="Verified Local TLS/API Connection">
            <Lock size={12} color="#10b981" />
          </span>
        )}
        <span>SECURE CONNECTION ESTABLISHED // CREATED BY</span>
        <a
          href="https://www.linkedin.com/in/mohit-meena-08a239332"
          target="_blank"
          rel="noopener noreferrer"
        >
          MOHIT MEENA
        </a>
      </div>
    </footer>
  );
};
