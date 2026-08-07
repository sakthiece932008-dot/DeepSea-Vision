import React from 'react';
import { Database } from 'lucide-react';

export default function ObjectList({ frameData }) {
  if (!frameData?.tracked_objects || frameData.tracked_objects.length === 0) {
    return (
      <div className="glass-effect rounded-lg border border-slate-700 p-4">
        <div className="flex items-center gap-2 mb-4">
          <Database className="w-5 h-5 text-blue-400" />
          <h3 className="text-lg font-semibold text-white">Tracked Objects</h3>
        </div>
        <div className="text-center py-8">
          <p className="text-slate-400">No objects detected</p>
        </div>
      </div>
    );
  }

  return (
    <div className="glass-effect rounded-lg border border-slate-700 p-4">
      <div className="flex items-center gap-2 mb-4">
        <Database className="w-5 h-5 text-blue-400" />
        <h3 className="text-lg font-semibold text-white">Tracked Objects ({frameData.tracked_objects.length})</h3>
      </div>

      <div className="space-y-2 max-h-96 overflow-y-auto">
        {frameData.tracked_objects.map((obj, idx) => (
          <div
            key={idx}
            className={`p-3 rounded-lg border ${
              obj.risk_level === 'high'
                ? 'bg-red-900 border-red-600'
                : obj.risk_level === 'medium'
                ? 'bg-yellow-900 border-yellow-600'
                : 'bg-green-900 border-green-600'
            }`}
          >
            <div className="flex justify-between items-start">
              <div>
                <div className="font-bold text-white">
                  {obj.class_name.toUpperCase()} #{obj.track_id}
                </div>
                <div className="text-xs text-slate-300 mt-1 space-y-1">
                  <div>Confidence: {(obj.confidence * 100).toFixed(0)}%</div>
                  <div>Speed: {obj.avg_speed.toFixed(1)} px/f</div>
                  <div>Direction: {obj.direction || 'N/A'}</div>
                  <div>Age: {obj.age_frames} frames</div>
                </div>
              </div>
              <div className="text-right">
                <div className={`text-xs font-bold px-2 py-1 rounded ${
                  obj.risk_level === 'high'
                    ? 'bg-red-600 text-white'
                    : obj.risk_level === 'medium'
                    ? 'bg-yellow-600 text-white'
                    : 'bg-green-600 text-white'
                }`}>
                  {obj.risk_level.toUpperCase()}
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
