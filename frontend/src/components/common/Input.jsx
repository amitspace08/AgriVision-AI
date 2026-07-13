import React from 'react';

/**
 * Premium Glassmorphic Input Field
 */
const Input = ({
  label,
  error,
  type = 'text',
  placeholder,
  className = '',
  icon: Icon,
  ...props
}) => {
  return (
    <div className={`flex flex-col gap-2 w-full ${className}`}>
      {label && (
        <label className="text-xs font-semibold uppercase tracking-wider text-slate-400">
          {label}
        </label>
      )}
      <div className="relative flex items-center">
        {Icon && (
          <div className="absolute left-4 text-slate-400 flex items-center pointer-events-none">
            <Icon className="text-lg" />
          </div>
        )}
        <input
          type={type}
          placeholder={placeholder}
          className={`
            w-full 
            px-4 
            py-3 
            rounded-xl 
            text-sm 
            glass-input 
            text-slate-100 
            placeholder-slate-500
            ${Icon ? 'pl-11' : ''}
            ${error ? 'border-rose-500/50 focus:border-rose-500 focus:shadow-[0_0_0_2px_rgba(244,63,94,0.2)]' : ''}
          `}
          {...props}
        />
      </div>
      {error && (
        <span className="text-xs text-rose-400 font-medium mt-0.5 animate-fade-in">
          {error}
        </span>
      )}
    </div>
  );
};

export default Input;
