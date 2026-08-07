import React, { useState, useEffect, useRef } from 'react';
import Dashboard from './components/Dashboard';
import AlertOverlay from './components/AlertOverlay';
import { useWebSocket } from './hooks/useWebSocket';

function App() {
  const [frameData, setFrameData] = useState(null);
  const [alerts, setAlerts] = useState([]);
  const [activeAlert, setActiveAlert] = useState(null);
  const ws = useWebSocket();
  const audioRef = useRef(null);

  useEffect(() => {
    if (!ws) return;

    const handleMessage = (event) => {
      try {
        const msg = JSON.parse(event.data);
        
        if (msg.type === 'frame_update') {
          setFrameData(msg.data);
          
          // Check for high-risk alerts
          const highRiskAlerts = msg.data.alerts?.filter(
            (alert) => alert.alert_type === 'high_risk'
          ) || [];
          
          if (highRiskAlerts.length > 0) {
            const alert = highRiskAlerts[0];
            setActiveAlert(alert);
            playAlertSound();
          }
        } else if (msg.type === 'alert') {
          const alert = msg.data;
          setAlerts((prev) => [alert, ...prev].slice(0, 50));
          
          if (alert.alert_type === 'high_risk') {
            setActiveAlert(alert);
            playAlertSound();
          }
        }
      } catch (error) {
        console.error('Failed to parse message:', error);
      }
    };

    ws.addEventListener('message', handleMessage);
    return () => ws.removeEventListener('message', handleMessage);
  }, [ws]);

  const playAlertSound = () => {
    // Play siren sound for high-risk alerts
    if (audioRef.current) {
      audioRef.current.play().catch((e) => console.log('Audio play failed:', e));
    }
  };

  const dismissAlert = () => {
    setActiveAlert(null);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-slate-900">
      {/* Siren audio */}
      <audio
        ref={audioRef}
        src="/siren.mp3"
        preload="auto"
      />

      {/* Main Dashboard */}
      <Dashboard frameData={frameData} alerts={alerts} />

      {/* High-Risk Alert Overlay */}
      {activeAlert && (
        <AlertOverlay alert={activeAlert} onDismiss={dismissAlert} />
      )}
    </div>
  );
}

export default App;
