import React from 'react';

/**
 * Standard Loading Spinner
 */
export const Spinner = ({ size = 'md', className = '' }) => {
  const sizes = {
    sm: 'w-4 h-4 border-2',
    md: 'w-8 h-8 border-3',
    lg: 'w-12 h-12 border-4',
  };
  return (
    <div className={`rounded-full border-brand-500/20 border-t-brand-500 animate-spin ${sizes[size]} ${className}`} />
  );
};

/**
 * Full Page Backdrop Loader
 */
export const PageLoader = ({ message = 'Loading AgriVision...' }) => {
  return (
    <div className="fixed inset-0 bg-dark-950/80 backdrop-blur-md flex flex-col items-center justify-center z-50 animate-fade-in">
      <div className="relative flex items-center justify-center mb-4">
        {/* Animated glowing outer ring */}
        <div className="absolute w-20 h-20 rounded-full border-2 border-brand-500/10 border-t-brand-500 animate-spin" />
        <div className="absolute w-16 h-16 rounded-full border-2 border-brand-300/10 border-b-brand-300 animate-spin [animation-direction:reverse]" />
        <svg className="w-8 h-8 text-brand-500 animate-pulse" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364-6.364l-.707.707M6.343 17.657l-.707-.707m0-12.728l.707.707m12.728 12.728l-.707-.707M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      </div>
      <p className="text-slate-400 font-medium text-sm tracking-wide animate-pulse">{message}</p>
    </div>
  );
};

/**
 * Skeleton Loader Card for Dashboard Metrics
 */
export const SkeletonCard = ({ className = '' }) => {
  return (
    <div className={`rounded-2xl glass-card p-6 flex flex-col gap-4 animate-pulse ${className}`}>
      <div className="flex justify-between items-center">
        <div className="h-4 w-24 bg-slate-800 rounded" />
        <div className="w-10 h-10 bg-slate-800 rounded-xl" />
      </div>
      <div className="h-8 w-32 bg-slate-800 rounded mt-2" />
      <div className="h-3 w-48 bg-slate-800 rounded mt-1" />
    </div>
  );
};

/**
 * Skeleton Loader for List Items
 */
export const SkeletonList = ({ count = 3, className = '' }) => {
  return (
    <div className={`flex flex-col gap-3 ${className}`}>
      {Array.from({ length: count }).map((_, index) => (
        <div key={index} className="flex items-center gap-4 p-4 rounded-xl glass-card animate-pulse">
          <div className="w-12 h-12 bg-slate-800 rounded-xl shrink-0" />
          <div className="flex-1 flex flex-col gap-2">
            <div className="h-4 w-1/3 bg-slate-800 rounded" />
            <div className="h-3 w-1/2 bg-slate-800 rounded" />
          </div>
          <div className="w-16 h-6 bg-slate-800 rounded-lg" />
        </div>
      ))}
    </div>
  );
};
