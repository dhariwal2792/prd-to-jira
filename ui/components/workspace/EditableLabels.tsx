'use client';

import React, { useState, useRef, useEffect, KeyboardEvent } from 'react';
import { X, Plus } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';

interface EditableLabelsProps {
  value: string[];
  onChange: (labels: string[]) => void;
}

export function EditableLabels({ value: labels, onChange }: EditableLabelsProps) {
  const [isAdding, setIsAdding] = useState(false);
  const [newLabel, setNewLabel] = useState('');
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (isAdding && inputRef.current) {
      inputRef.current.focus();
    }
  }, [isAdding]);

  const handleRemoveLabel = (index: number) => {
    const newLabels = labels.filter((_, i) => i !== index);
    onChange(newLabels);
  };

  const handleAddLabel = () => {
    const trimmedLabel = newLabel.trim();
    if (trimmedLabel && !labels.includes(trimmedLabel)) {
      onChange([...labels, trimmedLabel]);
      setNewLabel('');
      // Keep input open for adding more
    }
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleAddLabel();
    } else if (e.key === 'Escape') {
      e.preventDefault();
      setNewLabel('');
      setIsAdding(false);
    }
  };

  const handleBlur = () => {
    if (newLabel.trim()) {
      handleAddLabel();
    } else {
      setIsAdding(false);
    }
  };

  return (
    <div className="flex flex-wrap items-center gap-2">
      {labels.map((label, index) => (
        <Badge
          key={index}
          variant="secondary"
          className="group flex items-center gap-1 hover:bg-accent transition-colors duration-150"
        >
          <span>{label}</span>
          <button
            onClick={() => handleRemoveLabel(index)}
            className="opacity-0 group-hover:opacity-100 transition-opacity duration-150 hover:text-destructive"
            aria-label="Remove label"
          >
            <X className="w-3 h-3" />
          </button>
        </Badge>
      ))}

      {isAdding ? (
        <input
          ref={inputRef}
          type="text"
          value={newLabel}
          onChange={(e) => setNewLabel(e.target.value)}
          onKeyDown={handleKeyDown}
          onBlur={handleBlur}
          className="h-6 px-2 text-sm border border-border rounded outline-none focus:border-ring focus:ring-1 focus:ring-ring transition-all duration-150 min-w-[100px]"
          placeholder="New label..."
        />
      ) : (
        <button
          onClick={() => setIsAdding(true)}
          className={cn(
            'flex items-center justify-center w-6 h-6 rounded border border-dashed border-border',
            'hover:bg-accent hover:border-muted-foreground',
            'transition-colors duration-150 text-muted-foreground'
          )}
          aria-label="Add label"
        >
          <Plus className="w-4 h-4" />
        </button>
      )}
    </div>
  );
}
