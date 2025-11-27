'use client';

import React, { useState, useRef, useEffect, KeyboardEvent } from 'react';
import { cn } from '@/lib/utils';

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
  const [isExpanded, setIsExpanded] = useState(false);
  const [editValue, setEditValue] = useState(value);
  const [originalValue, setOriginalValue] = useState(value);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const TRUNCATE_LENGTH = 200; // ~2-3 lines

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
  const needsTruncation = value.length > TRUNCATE_LENGTH;
  const truncatedValue = needsTruncation && !isExpanded
    ? value.slice(0, TRUNCATE_LENGTH) + '...'
    : value;

  return (
    <div className="w-full">
      {/* Label */}
      <div className="mb-2">
        <span className="text-sm font-medium text-muted-foreground">{label}</span>
      </div>

      {/* Content */}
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
        <div>
          <div
            onClick={handleClick}
            className={cn(
              'cursor-text rounded p-2 transition-colors duration-150 hover:bg-zinc-100 dark:hover:bg-zinc-800 text-sm whitespace-pre-wrap',
              isPlaceholder && 'italic text-zinc-400'
            )}
          >
            {isPlaceholder ? placeholder : truncatedValue}
          </div>

          {/* Read more / Show less link */}
          {needsTruncation && !isPlaceholder && (
            <button
              onClick={(e) => {
                e.stopPropagation();
                setIsExpanded(!isExpanded);
              }}
              className="ml-2 mt-1 text-xs text-blue-600 dark:text-blue-400 hover:underline focus:outline-none"
            >
              {isExpanded ? 'Show less' : 'Read more'}
            </button>
          )}
        </div>
      )}
    </div>
  );
}
