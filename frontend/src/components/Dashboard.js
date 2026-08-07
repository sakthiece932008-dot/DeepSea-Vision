import React, { useEffect, useState } from 'react';
import { BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { AlertCircle, Eye, Activity, AlertTriangle } from 'lucide-react';
import SystemHealth from './SystemHealth';
import ObjectList from './ObjectList';
import AlertHistory from './AlertHistory';

export default function Dashboard({ frameData, alerts }) {
  const [threatMetrics, setThreatMetrics] = useState([]);
  const [objectStats, setObjectStats] = useState({});

  useEffect(() => {
    if (!frameData) return;

    // Update threat metrics
    setThreatMetrics((prev) => {
      const updated = [...prev, {
        time: new Date().toLocaleTimeString(),
        high: frameData.alerts?.filter((a) => a.alert_type === 'high_risk').length || 0,
        medium: frameData.alerts?.filter((a) => a.alert_type === 'medium_risk').length || 0,
      }].slice(-50);
      return updated;
    });

    // Update object statistics
    const stats = {};
    frameData.tracked_objects?.forEach((obj) => {
      stats[obj.class_name] = (stats[obj.class_name] || 0) + 1;
    });
    setObjectStats(stats);
  }, [frameData]);

  const threatLevel = frameData?.threat_level || { level: 'low', status: 'NORMAL' };
  const getThreatColor = (level) => {
    switch (level) {
      case 'high':
        return 'bg-red-900 border-red-600';
      case 'medium':
        return 'bg-yellow-900 border-yellow-600';
      default:
        return 'bg-green-900 border-green-600';
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-slate-900 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-4xl font-bold text-white mb-2">DeepSea Vision</h1>
            <p className="text-slate-400">Underwater AI Surveillance & Threat Detection</p>
          </div>
          <div className={`glass-effect p-6 rounded-lg border ${getThreatColor(threatLevel.level)}`}>
            <div className="text-sm font-semibold text-slate-300 mb-2">THREAT STATUS</div>
            <div className="text-3xl font-bold">{threatLevel.status}</div>
            <div className="text-xs text-slate-400 mt-2">{threatLevel.description}</div>
          </div>
        </div>

        {/* Main Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
          {/* Live Video Feed */}
          <div className="lg:col-span-2 glass-effect rounded-lg border border-slate-700 p-4 overflow-hidden">
            <div className="flex items-center gap-2 mb-4">
              <Eye className="w-5 h-5 text-blue-400" />
              <h2 className="text-lg font-semibold text-white">Live Feed</h2>
            </div>
            <div className="relative w-full bg-black rounded-lg overflow-hidden" style={{ aspectRatio: '16/9' }}>
              {frameData?.frame_bytes ? (
                <img
                  src={`data:image/jpeg;base64,${frameData.frame_bytes}`}
                  alt="Live Camera Feed"
                  className="w-full h-full object-cover"
                />
              ) : (
                <div className="w-full h-full flex items-center justify-center">
                  <div className="text-center">
                    <Activity className="w-12 h-12 text-slate-500 mx-auto mb-2 animate-spin" />
                    <p className="text-slate-400">Connecting to camera...</p>
                  </div>
                </div>
              )}
              
              {/* Bounding Boxes Overlay */}
              {frameData?.tracked_objects && (
                <div className="absolute inset-0 pointer-events-none">
                  {frameData.tracked_objects.map((obj, idx) => (
                    <div
                      key={idx}
                      className="absolute border-2"
                      style={{
                        left: `${(obj.bbox[0] / frameData.frame_shape[1]) * 100}%`,
                        top: `${(obj.bbox[1] / frameData.frame_shape[0]) * 100}%`,
                        width: `${((obj.bbox[2] - obj.bbox[0]) / frameData.frame_shape[1]) * 100}%`,
                        height: `${((obj.bbox[3] - obj.bbox[1]) / frameData.frame_shape[0]) * 100}%`,
                        borderColor: obj.risk_level === 'high' ? '#dc2626' : obj.risk_level === 'medium' ? '#f59e0b' : '#22c55e',
                      }}
                    >
                      <div className="text-xs font-bold px-2 py-1" style={{
                        backgroundColor: obj.risk_level === 'high' ? '#dc2626' : obj.risk_level === 'medium' ? '#f59e0b' : '#22c55e',
                      }}>
                        {obj.class_name} #{obj.track_id}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* FPS Counter */}
            {frameData?.fps && (
              <div className="mt-4 flex justify-between text-sm text-slate-400">
                <span>FPS: {frameData.fps.toFixed(1)}</span>
                <span>Frame: {frameData.frame_id}</span>
              </div>
            )}
          </div>

          {/* System Health & Alert Status */}
          <div className="space-y-6">
            <SystemHealth frameData={frameData} />
            
            <div className="glass-effect rounded-lg border border-slate-700 p-4">
              <div className="flex items-center gap-2 mb-4">
                <AlertTriangle className="w-5 h-5 text-yellow-400" />
                <h3 className="text-lg font-semibold text-white">Alert Status</h3>
              </div>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-slate-300">High Risk</span>
                  <span className="font-bold text-red-400">
                    {frameData?.alerts?.filter((a) => a.alert_type === 'high_risk').length || 0}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-300">Medium Risk</span>
                  <span className="font-bold text-yellow-400">
                    {frameData?.alerts?.filter((a) => a.alert_type === 'medium_risk').length || 0}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-300">Total Objects</span>
                  <span className="font-bold text-green-400">
                    {frameData?.tracked_objects?.length || 0}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          {/* Alert Timeline */}
          <div className="glass-effect rounded-lg border border-slate-700 p-4">
            <h3 className="text-lg font-semibold text-white mb-4">Alert Timeline</h3>
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={threatMetrics.slice(-20)}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148, 163, 184, 0.1)" />
                <XAxis dataKey="time" stroke="rgba(148, 163, 184, 0.5)" />
                <YAxis stroke="rgba(148, 163, 184, 0.5)" />
                <Tooltip contentStyle={{ backgroundColor: 'rgba(15, 23, 42, 0.9)', border: '1px solid rgba(148, 163, 184, 0.2)' }} />
                <Bar dataKey="high" stackId="a" fill="#dc2626" />
                <Bar dataKey="medium" stackId="a" fill="#f59e0b" />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Object Statistics */}
          <div className="glass-effect rounded-lg border border-slate-700 p-4">
            <h3 className="text-lg font-semibold text-white mb-4">Detected Objects</h3>
            <div className="space-y-2">
              {Object.entries(objectStats)
                .sort(([, a], [, b]) => b - a)
                .map(([className, count]) => (
                  <div key={className} className="flex justify-between items-center">
                    <span className="text-slate-300 capitalize">{className}</span>
                    <div className="flex items-center gap-2">
                      <div className="w-24 bg-slate-700 rounded-full h-2">
                        <div
                          className="bg-blue-500 h-2 rounded-full"
                          style={{ width: `${Math.min((count / 20) * 100, 100)}%` }}
                        />
                      </div>
                      <span className="font-bold text-white w-6 text-right">{count}</span>
                    </div>
                  </div>
                ))}
            </div>
          </div>
        </div>

        {/* Object List & Alert History */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <ObjectList frameData={frameData} />
          <AlertHistory alerts={alerts} />
        </div>
      </div>
    </div>
  );
}
