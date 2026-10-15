import React, { useEffect, useRef } from 'react';

export interface LogEntry {
  id: string;
  time: string;
  text: string;
  type?: 'normal' | 'info' | 'success' | 'error';
}

interface Props {
  logs: LogEntry[];
}

export const CyberConsole: React.FC<Props> = ({ logs }) => {
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [logs]);

  return (
    <div className="console-output" ref={scrollRef}>
      {logs.map((log) => (
        <div key={log.id} className={`log-line ${log.type || 'normal'}`}>
          <span className="prompt">&gt;</span>
          <span style={{ color: '#64748b', marginRight: '4px' }}>[{log.time}]</span>
          <span>{log.text}</span>
        </div>
      ))}
    </div>
  );
};
