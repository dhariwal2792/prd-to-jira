'use client';

import React, { useState, useRef, useEffect, KeyboardEvent } from 'react';
import { X, Plus } from 'lucide-react';
import { cn } from '@/lib/utils';
import { CollapsibleSection } from '../editable/CollapsibleSection';

interface EditableCriteriaProps {
  value: string[];
  onChange: (criteria: string[]) => void;
  defaultExpanded?: boolean;
}

export function EditableCriteria({
  value: criteria,
  onChange,
  defaultExpanded = false,
}: EditableCriteriaProps) {
  const [editingIndex, setEditingIndex] = useState<number | null>(null);
  const [editValue, setEditValue] = useState('');
  const [isAddingNew, setIsAddingNew] = useState(false);
  const [newCriterion, setNewCriterion] = useState('');
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if ((editingIndex !== null || isAddingNew) && inputRef.current) {
      inputRef.current.focus();
    }
  }, [editingIndex, isAddingNew]);

  const handleStartEdit = (index: number, value: string) => {
    setEditingIndex(index);
    setEditValue(value);
  };

  const handleSaveEdit = () => {
    if (editingIndex !== null) {
      const trimmedValue = editValue.trim();
      if (trimmedValue) {
        const newCriteria = [...criteria];
        newCriteria[editingIndex] = trimmedValue;
        onChange(newCriteria);
      }
      setEditingIndex(null);
      setEditValue('');
    }
  };

  const handleCancelEdit = () => {
    setEditingIndex(null);
    setEditValue('');
  };

  const handleRemove = (index: number) => {
    const newCriteria = criteria.filter((_, i) => i !== index);
    onChange(newCriteria);
  };

  const handleAddNew = () => {
    const trimmedValue = newCriterion.trim();
    if (trimmedValue) {
      onChange([...criteria, trimmedValue]);
      setNewCriterion('');
      // Keep input open for adding more
    }
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLInputElement>, isNew = false) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      if (isNew) {
        handleAddNew();
      } else {
        handleSaveEdit();
      }
    } else if (e.key === 'Escape') {
      e.preventDefault();
      if (isNew) {
        setNewCriterion('');
        if (!newCriterion.trim()) {
          setIsAddingNew(false);
        }
      } else {
        handleCancelEdit();
      }
    }
  };

  const handleBlur = (isNew = false) => {
    if (isNew) {
      if (newCriterion.trim()) {
        handleAddNew();
      } else {
        setIsAddingNew(false);
      }
    } else {
      handleSaveEdit();
    }
  };

  return (
    <CollapsibleSection
      title="Acceptance Criteria"
      badge={criteria.length}
      defaultOpen={defaultExpanded}
    >
      <ul className="space-y-2">
        {criteria.map((criterion, index) => (
          <li key={index} className="flex items-start gap-2 group">
            <span className="text-zinc-400 mt-1">•</span>
            {editingIndex === index ? (
              <input
                ref={inputRef}
                type="text"
                value={editValue}
                onChange={(e) => setEditValue(e.target.value)}
                onKeyDown={(e) => handleKeyDown(e)}
                onBlur={() => handleBlur()}
                className="flex-1 bg-transparent border border-zinc-300 dark:border-zinc-700 rounded px-2 py-1 outline-none focus:ring-2 focus:ring-blue-600 transition-all duration-150 text-sm"
              />
            ) : (
              <>
                <span
                  onClick={() => handleStartEdit(index, criterion)}
                  className="flex-1 cursor-text rounded px-2 py-1 hover:bg-zinc-100 dark:hover:bg-zinc-800 transition-colors duration-150 text-sm"
                >
                  {criterion}
                </span>
                <button
                  onClick={() => handleRemove(index)}
                  className="opacity-0 group-hover:opacity-100 transition-opacity duration-150 text-zinc-400 hover:text-red-600 mt-1"
                  aria-label="Remove criterion"
                >
                  <X className="w-4 h-4" />
                </button>
              </>
            )}
          </li>
        ))}
        {isAddingNew && (
          <li className="flex items-start gap-2">
            <span className="text-zinc-400 mt-1">•</span>
            <input
              ref={inputRef}
              type="text"
              value={newCriterion}
              onChange={(e) => setNewCriterion(e.target.value)}
              onKeyDown={(e) => handleKeyDown(e, true)}
              onBlur={() => handleBlur(true)}
              className="flex-1 bg-transparent border border-zinc-300 dark:border-zinc-700 rounded px-2 py-1 outline-none focus:ring-2 focus:ring-blue-600 transition-all duration-150 text-sm"
              placeholder="New criterion..."
            />
          </li>
        )}
      </ul>
      {!isAddingNew && (
        <button
          onClick={() => setIsAddingNew(true)}
          className={cn(
            'flex items-center gap-2 mt-3 px-2 py-1 rounded text-sm text-zinc-600 dark:text-zinc-400',
            'hover:bg-zinc-100 dark:hover:bg-zinc-800 hover:text-zinc-900 dark:hover:text-zinc-100',
            'transition-colors duration-150'
          )}
        >
          <Plus className="w-4 h-4" />
          Add criterion
        </button>
      )}
    </CollapsibleSection>
  );
}
