'use client';

import React, { useState, useRef, useEffect, KeyboardEvent } from 'react';
import { cn } from '@/lib/utils';

interface EditableTitleProps {
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  className?: string;
  as?: 'h2' | 'h3' | 'span';
}

export function EditableTitle({
  value,
  onChange,
  placeholder = 'Click to edit',
  className,
  as: Component = 'h2',
}: EditableTitleProps) {
  const [isEditing, setIsEditing] = useState(false);
  const [editValue, setEditValue] = useState(value);
  const [originalValue, setOriginalValue] = useState(value);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (isEditing && inputRef.current) {
      inputRef.current.focus();
      inputRef.current.select();
    }
  }, [isEditing]);

  const handleClick = () => {
    setOriginalValue(value);
    setEditValue(value);
    setIsEditing(true);
  };

  const handleSave = () => {
    const trimmedValue = editValue.trim();
    if (trimmedValue) {
      onChange(trimmedValue);
      setIsEditing(false);
    } else {
      // Revert to original if empty
      setEditValue(originalValue);
      setIsEditing(false);
    }
  };

  const handleCancel = () => {
    setEditValue(originalValue);
    setIsEditing(false);
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleSave();
    } else if (e.key === 'Escape') {
      e.preventDefault();
      handleCancel();
    } else if (e.key === 'Tab') {
      handleSave();
    }
  };

  const handleBlur = () => {
    handleSave();
  };

  if (isEditing) {
    return (
      <input
        ref={inputRef}
        type="text"
        value={editValue}
        onChange={(e) => setEditValue(e.target.value)}
        onKeyDown={handleKeyDown}
        onBlur={handleBlur}
        className={cn(
          'w-full bg-transparent border-none outline-none focus:ring-2 focus:ring-blue-600 rounded px-1 -ml-1 transition-all duration-150',
          Component === 'h2' && 'text-2xl font-semibold',
          Component === 'h3' && 'text-xl font-semibold',
          Component === 'span' && 'text-base',
          className
        )}
        placeholder={placeholder}
      />
    );
  }

  return (
    <Component
      onClick={handleClick}
      className={cn(
        'cursor-text rounded px-1 -ml-1 transition-colors duration-150 hover:bg-zinc-100 dark:hover:bg-zinc-800',
        !value && 'italic text-zinc-400',
        className
      )}
    >
      {value || placeholder}
    </Component>
  );
}
