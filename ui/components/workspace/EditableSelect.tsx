'use client';

import React from 'react';
import { cn } from '@/lib/utils';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';

interface EditableSelectProps {
  value: string;
  onChange: (value: string) => void;
  options: { value: string; label: string; color?: string }[];
  size?: 'sm' | 'md';
}

export function EditableSelect({
  value,
  onChange,
  options,
  size = 'md',
}: EditableSelectProps) {
  const currentOption = options.find((opt) => opt.value === value);

  return (
    <Select value={value} onValueChange={onChange}>
      <SelectTrigger
        className={cn(
          'inline-flex w-auto min-w-[120px] border-none shadow-none hover:bg-zinc-100 dark:hover:bg-zinc-800 transition-colors duration-150',
          size === 'sm' && 'h-7 text-sm px-2',
          size === 'md' && 'h-8 text-sm px-3'
        )}
      >
        <div className="flex items-center gap-2">
          {currentOption?.color && (
            <div
              className="w-2 h-2 rounded-full"
              style={{ backgroundColor: currentOption.color }}
            />
          )}
          <SelectValue />
        </div>
      </SelectTrigger>
      <SelectContent>
        {options.map((option) => (
          <SelectItem key={option.value} value={option.value}>
            <div className="flex items-center gap-2">
              {option.color && (
                <div
                  className="w-2 h-2 rounded-full"
                  style={{ backgroundColor: option.color }}
                />
              )}
              <span>{option.label}</span>
            </div>
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  );
}
