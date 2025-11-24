'use client';

import React, { useState, useRef, useEffect, KeyboardEvent } from 'react';
import { cn } from '@/lib/utils';
import { CollapsibleSection } from '../editable/CollapsibleSection';

interface EditableTextareaProps {
  value: string;
  onChange: (value: string) => void;
  label?: string;
  placeholder?: string;
  defaultExpanded?: boolean;
}

export function EditableTextarea({
  value,
  onChange,
  label = 'Description',
  placeholder = 'Click to add...',
  defaultExpanded = false,
}: EditableTextareaProps) {
  const [isEditing, setIsEditing] = useState(false);
  const [editValue, setEditValue] = useState(value);
  const [originalValue, setOriginalValue] = useState(value);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (isEditing && textareaRef.current) {
      textareaRef.current.focus();
      // Auto-grow textarea
      adjustTextareaHeight();
    }
  }, [isEditing]);

  useEffect(() => {
    if (isEditing) {
      adjustTextareaHeight();
    }
  }, [editValue, isEditing]);

  const adjustTextareaHeight = () => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
    }
  };

  const handleClick = () => {
    if (!isEditing) {
      setOriginalValue(value);
      setEditValue(value);
      setIsEditing(true);
    }
  };

  const handleSave = () => {
    onChange(editValue.trim());
    setIsEditing(false);
  };

  const handleCancel = () => {
    setEditValue(originalValue);
    setIsEditing(false);
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') {
      e.preventDefault();
      handleSave();
    } else if (e.key === 'Escape') {
      e.preventDefault();
      handleCancel();
    }
  };

  const handleBlur = () => {
    handleSave();
  };

  const displayValue = value || placeholder;
  const isPlaceholder = !value;
  const truncatedValue = displayValue.length > 100
    ? displayValue.slice(0, 100) + '...'
    : displayValue;

  return (
    <CollapsibleSection title={label} defaultOpen={defaultExpanded}>
      {isEditing ? (
        <textarea
          ref={textareaRef}
          value={editValue}
          onChange={(e) => setEditValue(e.target.value)}
          onKeyDown={handleKeyDown}
          onBlur={handleBlur}
          className="w-full min-h-[100px] bg-transparent border border-zinc-300 dark:border-zinc-700 rounded p-2 outline-none focus:ring-2 focus:ring-blue-600 transition-all duration-150 resize-none text-sm"
          placeholder={placeholder}
        />
      ) : (
        <div
          onClick={handleClick}
          className={cn(
            'cursor-text rounded p-2 transition-colors duration-150 hover:bg-zinc-100 dark:hover:bg-zinc-800 text-sm whitespace-pre-wrap',
            isPlaceholder && 'italic text-zinc-400'
          )}
        >
          {truncatedValue}
        </div>
      )}
    </CollapsibleSection>
  );
}
