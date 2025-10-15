import React from 'react';

export function ProgressBar({ progress }) {
  return (
    <div className="w-full bg-gray-200 rounded-full h-4 mt-4">
      <div
        className="bg-blue-500 h-4 rounded-full transition-all duration-500"
        style={{ width: `${progress}%` }}
      >
        <span className="text-xs text-white absolute right-0 mr-2">
          {Math.round(progress)}%
        </span>
      </div>
    </div>
  );
}