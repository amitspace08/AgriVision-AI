import React from 'react';

/**
 * Premium Glassmorphic Card Container
 */
const Card = ({ 
  children, 
  className = '', 
  hoverable = false, 
  onClick,
  ...props 
}) => {
  return (
    <div
      onClick={onClick}
      className={`
        rounded-2xl 
        glass-card 
        p-6 
        ${hoverable ? 'glass-card-hover cursor-pointer' : ''} 
        ${onClick && !hoverable ? 'cursor-pointer hover:border-slate-700 transition-colors' : ''}
        ${className}
      `}
      {...props}
    >
      {children}
    </div>
  );
};

export default Card;
