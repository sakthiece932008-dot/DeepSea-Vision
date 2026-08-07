import React from 'react';
import { Bell } from 'lucide-react';

export default function AlertHistory({ alerts }) {
  if (!alerts || alerts.length === 0) {
    return (
      <div className="glass-effect rounded-lg border border-slate-700 p-4">
        <div className="flex items-center gap-2 mb-4">
          <Bell className="w-5 h-5 text-orange-400" />
          <h3 className="text-lg font-semibold text-white">Alert History</h3>
        </div>
        <div className="text-center py-8">
          <p className="text-slate-400">No alerts</p>
        </div>
      </div>
    );
  }

  return (
    <div className="glass-effect rounded-lg border border-slate-700 p-4">
      <div className="flex items-center gap-2 mb-4">
        <Bell className="w-5 h-5 text-orange-400" />
        <h3 className="text-lg font-semibold text-white">Alert History ({alerts.length})</h3>
      </div>

      <div className="space-y-2 max-h-96 overflow-y-auto">
        {alerts.slice(0, 20).map((alert, idx) => (
          <div
            key={idx}
            className={`p-3 rounded-lg border text-xs ${
              alert.alert_type === 'high_risk'
                ? 'bg-red-900 border-red-600'
                : alert.alert_type === 'medium_risk'
                ? 'bg-yellow-900 border-yellow-600'
                : 'bg-blue-900 border-blue-600'
            }`}
          >
            <div className="flex justify-between items-start">
              <div>
                <div className="font-bold text-white capitalize">
                  {alert.alert_type?.replace(/_/g, ' ')}
                </div>
                <div className="text-slate-300 mt-1">
                  {alert.class_name && `${alert.class_name} #${alert.track_id}`}
                  {alert.anomaly_type && `Anomaly: ${alert.anomaly_type}`}
                </div>
                {alert.reason && (
                  <div className="text-slate-400 mt-1 italic">{alert.reason}</div>
                )}
              </div>
              {alert.confidence && (
                <div className="text-right">
                  <div className="font-bold text-white">
                    {(alert.confidence * 100).toFixed(0)}%
                  </div>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
