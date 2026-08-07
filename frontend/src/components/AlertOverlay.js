import React from 'react';
import { AlertTriangle, X } from 'lucide-react';

export default function AlertOverlay({ alert, onDismiss }) {
  return (
    <div className="fixed inset-0 bg-black bg-opacity-75 flex items-center justify-center z-50">
      {/* Full-screen red flashing border */}
      <div className="fixed inset-0 border-8 border-red-600 siren-pulse pointer-events-none" />

      {/* Modal */}
      <div className="bg-red-950 border-4 border-red-600 rounded-lg p-8 max-w-md w-full mx-4 glass-effect siren-pulse">
        <div className="flex items-center gap-3 mb-4">
          <AlertTriangle className="w-8 h-8 text-red-400 animate-bounce" />
          <h1 className="text-3xl font-bold text-red-300">HIGH RISK ALERT</h1>
        </div>

        <div className="space-y-4 mb-6">
          <div>
            <div className="text-sm font-semibold text-red-200">Potential Hazard Detected</div>
            <div className="text-2xl font-bold text-white mt-1">{alert.class_name}</div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <div className="text-xs text-red-200">Confidence</div>
              <div className="text-lg font-bold text-red-300">{(alert.confidence * 100).toFixed(0)}%</div>
            </div>
            <div>
              <div className="text-xs text-red-200">Tracking ID</div>
              <div className="text-lg font-bold text-red-300">#{alert.track_id}</div>
            </div>
          </div>

          <div>
            <div className="text-xs text-red-200">Reason</div>
            <div className="text-sm text-red-100 mt-1">{alert.reason}</div>
          </div>
        </div>

        <div className="bg-red-900 border border-red-600 rounded p-3 mb-6">
          <p className="text-sm text-red-100">
            ⚠️ OPERATOR ACTION REQUIRED
          </p>
          <p className="text-xs text-red-200 mt-1">
            Confirm receipt and take appropriate countermeasures.
          </p>
        </div>

        <button
          onClick={onDismiss}
          className="w-full bg-red-600 hover:bg-red-700 text-white font-bold py-3 px-4 rounded-lg transition-colors flex items-center justify-center gap-2"
        >
          <X className="w-5 h-5" />
          ACKNOWLEDGE ALERT
        </button>
      </div>

      {/* Siren notification text */}
      <div className="fixed top-8 left-1/2 transform -translate-x-1/2 bg-red-600 text-white px-8 py-2 rounded-full font-bold animate-pulse">
        🚨 SIREN ACTIVE 🚨
      </div>
    </div>
  );
}
