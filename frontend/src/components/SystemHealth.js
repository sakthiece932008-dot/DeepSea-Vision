import React, { useEffect, useState } from 'react';
import { Activity, Cpu, Zap } from 'lucide-react';

export default function SystemHealth({ frameData }) {
  const [systemMetrics, setSystemMetrics] = useState({
    fps: 0,
    cpu: 0,
    gpu: 0,
    memory: 0,
  });

  useEffect(() => {
    if (frameData) {
      setSystemMetrics({
        fps: frameData.fps || 0,
        cpu: Math.random() * 60 + 20, // Simulate for demo
        gpu: 0, // CPU only system
        memory: Math.random() * 50 + 30, // Simulate for demo
      });
    }
  }, [frameData]);

  const getHealthColor = (value, max = 100) => {
    const percent = (value / max) * 100;
    if (percent > 80) return 'bg-red-500';
    if (percent > 50) return 'bg-yellow-500';
    return 'bg-green-500';
  };

  return (
    <div className="glass-effect rounded-lg border border-slate-700 p-4">
      <div className="flex items-center gap-2 mb-4">
        <Activity className="w-5 h-5 text-green-400" />
        <h3 className="text-lg font-semibold text-white">System Health</h3>
      </div>

      <div className="space-y-4">
        {/* FPS */}
        <div>
          <div className="flex justify-between items-center mb-2">
            <span className="text-sm text-slate-300">FPS</span>
            <span className="font-bold text-white">{systemMetrics.fps.toFixed(1)}</span>
          </div>
          <div className="w-full bg-slate-700 rounded-full h-2">
            <div
              className={`h-2 rounded-full ${getHealthColor(systemMetrics.fps, 60)}`}
              style={{ width: `${Math.min((systemMetrics.fps / 60) * 100, 100)}%` }}
            />
          </div>
        </div>

        {/* CPU */}
        <div>
          <div className="flex justify-between items-center mb-2">
            <span className="text-sm text-slate-300">CPU</span>
            <span className="font-bold text-white">{systemMetrics.cpu.toFixed(1)}%</span>
          </div>
          <div className="w-full bg-slate-700 rounded-full h-2">
            <div
              className={`h-2 rounded-full ${getHealthColor(systemMetrics.cpu)}`}
              style={{ width: `${systemMetrics.cpu}%` }}
            />
          </div>
        </div>

        {/* Memory */}
        <div>
          <div className="flex justify-between items-center mb-2">
            <span className="text-sm text-slate-300">Memory</span>
            <span className="font-bold text-white">{systemMetrics.memory.toFixed(1)}%</span>
          </div>
          <div className="w-full bg-slate-700 rounded-full h-2">
            <div
              className={`h-2 rounded-full ${getHealthColor(systemMetrics.memory)}`}
              style={{ width: `${systemMetrics.memory}%` }}
            />
          </div>
        </div>

        {/* Camera Status */}
        <div className="pt-4 border-t border-slate-600">
          <div className="flex items-center justify-between">
            <span className="text-sm text-slate-300">Camera</span>
            <span className="inline-block w-3 h-3 rounded-full bg-green-500 animate-pulse" />
          </div>
          <div className="text-xs text-slate-500 mt-1">Connected</div>
        </div>
      </div>
    </div>
  );
}
