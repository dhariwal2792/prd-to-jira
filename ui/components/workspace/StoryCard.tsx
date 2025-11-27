'use client';

import { Story, StoryPoints } from '@/lib/types';
import { Card } from '@/components/ui/card';
import { GripVertical, Trash2, ChevronRight, Sparkles, X, Plus } from 'lucide-react';
import { EditableTitle } from './EditableTitle';
import { EditableSelect } from './EditableSelect';
import { ConfirmDialog } from '@/components/shared/ConfirmDialog';
import { StoryRefinePanel } from './StoryRefinePanel';
import { useState, useRef, useEffect } from 'react';
import { useSortable } from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
import { motion, AnimatePresence } from 'framer-motion';
import { Button } from '@/components/ui/button';
import { cn } from '@/lib/utils';

interface StoryCardProps {
  story: Story;
  epicIndex: number;
  storyIndex: number;
  onUpdate: (story: Story) => void;
  onDelete: (storyId: string) => void;
}

const STORY_POINTS_OPTIONS = [
  { value: '1', label: '1' },
  { value: '2', label: '2' },
  { value: '3', label: '3' },
  { value: '5', label: '5' },
  { value: '8', label: '8' },
  { value: '13', label: '13' },
  { value: '21', label: '21' },
];

const PRIORITY_OPTIONS = [
  { value: 'high', label: 'High' },
  { value: 'medium', label: 'Medium' },
  { value: 'low', label: 'Low' },
];

export function StoryCard({ story, epicIndex, storyIndex, onUpdate, onDelete }: StoryCardProps) {
  const [isHovered, setIsHovered] = useState(false);
  const [showDescription, setShowDescription] = useState(false);
  const [showCriteria, setShowCriteria] = useState(false);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [showRefinePanel, setShowRefinePanel] = useState(false);
  const [isEditingDescription, setIsEditingDescription] = useState(false);
  const [descriptionValue, setDescriptionValue] = useState(story.description);
  const descriptionRef = useRef<HTMLTextAreaElement>(null);
  const [editingCriteriaIndex, setEditingCriteriaIndex] = useState<number | null>(null);
  const [editCriteriaValue, setEditCriteriaValue] = useState('');
  const [isAddingCriteria, setIsAddingCriteria] = useState(false);
  const [newCriteriaValue, setNewCriteriaValue] = useState('');
  const criteriaInputRef = useRef<HTMLInputElement>(null);

  const {
    attributes,
    listeners,
    setNodeRef,
    transform,
    transition,
    isDragging,
  } = useSortable({ id: story.id });

  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
    opacity: isDragging ? 0.5 : 1,
  };

  const handleDelete = () => {
    onDelete(story.id);
    setShowDeleteConfirm(false);
  };

  const handleDescriptionSave = () => {
    onUpdate({ ...story, description: descriptionValue.trim() });
    setIsEditingDescription(false);
  };

  const handleDescriptionCancel = () => {
    setDescriptionValue(story.description);
    setIsEditingDescription(false);
  };

  useEffect(() => {
    if (isEditingDescription && descriptionRef.current) {
      descriptionRef.current.focus();
      descriptionRef.current.style.height = 'auto';
      descriptionRef.current.style.height = `${descriptionRef.current.scrollHeight}px`;
    }
  }, [isEditingDescription]);

  useEffect(() => {
    if (isEditingDescription && descriptionRef.current) {
      descriptionRef.current.style.height = 'auto';
      descriptionRef.current.style.height = `${descriptionRef.current.scrollHeight}px`;
    }
  }, [descriptionValue, isEditingDescription]);

  useEffect(() => {
    if ((editingCriteriaIndex !== null || isAddingCriteria) && criteriaInputRef.current) {
      criteriaInputRef.current.focus();
    }
  }, [editingCriteriaIndex, isAddingCriteria]);

  const handleStartEditCriteria = (index: number, value: string) => {
    setEditingCriteriaIndex(index);
    setEditCriteriaValue(value);
  };

  const handleSaveCriteria = () => {
    if (editingCriteriaIndex !== null) {
      const trimmedValue = editCriteriaValue.trim();
      if (trimmedValue) {
        const newCriteria = [...story.acceptanceCriteria];
        newCriteria[editingCriteriaIndex] = trimmedValue;
        onUpdate({ ...story, acceptanceCriteria: newCriteria });
      }
      setEditingCriteriaIndex(null);
      setEditCriteriaValue('');
    }
  };

  const handleCancelEditCriteria = () => {
    setEditingCriteriaIndex(null);
    setEditCriteriaValue('');
  };

  const handleRemoveCriteria = (index: number) => {
    const newCriteria = story.acceptanceCriteria.filter((_, i) => i !== index);
    onUpdate({ ...story, acceptanceCriteria: newCriteria });
  };

  const handleAddCriteria = () => {
    const trimmedValue = newCriteriaValue.trim();
    if (trimmedValue) {
      onUpdate({ ...story, acceptanceCriteria: [...story.acceptanceCriteria, trimmedValue] });
      setNewCriteriaValue('');
    }
  };

  return (
    <>
    <motion.div
      ref={setNodeRef}
      style={style}
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, scale: 0.95 }}
      transition={{ duration: 0.15 }}
      layout
    >
      <Card
        className={`
          border bg-secondary/50 backdrop-blur-sm
          transition-all duration-150 ease-out
          ${isDragging ? 'shadow-lg scale-[1.01] border-primary/30' : 'shadow-none'}
          ${isHovered ? 'border-muted-foreground/20 bg-secondary/70' : 'border-border'}
        `}
        onMouseEnter={() => setIsHovered(true)}
        onMouseLeave={() => setIsHovered(false)}
      >
        <div className="p-4">
          <div className="flex items-start gap-3">
            {/* Drag Handle */}
            <motion.div
              {...attributes}
              {...listeners}
              initial={{ opacity: 0 }}
              animate={{ opacity: isHovered ? 1 : 0 }}
              transition={{ duration: 0.12 }}
              className="mt-0.5 text-muted-foreground cursor-grab active:cursor-grabbing hover:text-foreground transition-colors"
            >
              <GripVertical className="h-5 w-5" />
            </motion.div>

            {/* Content */}
            <div className="flex-1 min-w-0">
              {/* Title */}
              <EditableTitle
                value={story.title}
                onChange={(title) => onUpdate({ ...story, title })}
                className="text-base font-medium tracking-tight"
                as="h3"
              />

              {/* Meta Row */}
              <div className="flex flex-wrap items-center gap-3 mt-2 text-xs">
                <div className="flex items-center gap-1.5">
                  <span className="text-muted-foreground font-medium">Points:</span>
                  <EditableSelect
                    value={story.storyPoints.toString()}
                    onChange={(storyPoints) => onUpdate({ ...story, storyPoints: parseInt(storyPoints) as StoryPoints })}
                    options={STORY_POINTS_OPTIONS}
                  />
                </div>
                <div className="flex items-center gap-1.5">
                  <span className="text-muted-foreground font-medium">Priority:</span>
                  <EditableSelect
                    value={story.priority}
                    onChange={(priority) => onUpdate({ ...story, priority: priority as 'high' | 'medium' | 'low' })}
                    options={PRIORITY_OPTIONS}
                  />
                </div>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setShowRefinePanel(true)}
                  className="gap-1.5 h-7 px-2 text-xs"
                >
                  <Sparkles className="h-3.5 w-3.5" />
                  Refine with AI
                </Button>
              </div>

              {/* Description */}
              <div className="mt-3">
                <motion.button
                  onClick={() => setShowDescription(!showDescription)}
                  className="flex items-center gap-1 text-xs font-medium text-muted-foreground hover:text-foreground transition-smooth"
                  whileHover={{ x: 2 }}
                  whileTap={{ scale: 0.98 }}
                >
                  <motion.div
                    animate={{ rotate: showDescription ? 90 : 0 }}
                    transition={{ duration: 0.15 }}
                  >
                    <ChevronRight className="h-3.5 w-3.5" />
                  </motion.div>
                  Description
                </motion.button>
                <AnimatePresence>
                  {showDescription && (
                    <motion.div
                      initial={{ height: 0, opacity: 0 }}
                      animate={{ height: 'auto', opacity: 1 }}
                      exit={{ height: 0, opacity: 0 }}
                      transition={{ duration: 0.2 }}
                      className="overflow-hidden"
                    >
                      <div className="mt-2">
                        {isEditingDescription ? (
                          <textarea
                            ref={descriptionRef}
                            value={descriptionValue}
                            onChange={(e) => setDescriptionValue(e.target.value)}
                            onKeyDown={(e) => {
                              if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') {
                                e.preventDefault();
                                handleDescriptionSave();
                              } else if (e.key === 'Escape') {
                                e.preventDefault();
                                handleDescriptionCancel();
                              }
                            }}
                            onBlur={handleDescriptionSave}
                            className="w-full min-h-[100px] bg-transparent border border-border rounded p-2 outline-none focus:border-ring focus:ring-1  focus:ring-ring transition-all duration-150 resize-none text-sm"
                            placeholder="Add story description..."
                          />
                        ) : (
                          <div
                            onClick={() => setIsEditingDescription(true)}
                            className={cn(
                              'cursor-text rounded p-2 transition-colors duration-150 hover:bg-accent text-sm whitespace-pre-wrap',
                              !story.description && 'italic text-muted-foreground'
                            )}
                          >
                            {story.description || 'Add story description...'}
                          </div>
                        )}
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>

              {/* Acceptance Criteria */}
              <div className="mt-2">
                <motion.button
                  onClick={() => setShowCriteria(!showCriteria)}
                  className="flex items-center gap-1 text-xs font-medium text-muted-foreground hover:text-foreground transition-smooth"
                  whileHover={{ x: 2 }}
                  whileTap={{ scale: 0.98 }}
                >
                  <motion.div
                    animate={{ rotate: showCriteria ? 90 : 0 }}
                    transition={{ duration: 0.15 }}
                  >
                    <ChevronRight className="h-3.5 w-3.5" />
                  </motion.div>
                  Acceptance Criteria
                  {story.acceptanceCriteria.length > 0 && (
                    <span className="ml-1 text-xs text-muted-foreground">({story.acceptanceCriteria.length})</span>
                  )}
                </motion.button>
                <AnimatePresence>
                  {showCriteria && (
                    <motion.div
                      initial={{ height: 0, opacity: 0 }}
                      animate={{ height: 'auto', opacity: 1 }}
                      exit={{ height: 0, opacity: 0 }}
                      transition={{ duration: 0.2 }}
                      className="overflow-hidden"
                    >
                      <div className="mt-2">
                        <ul className="space-y-2">
                          {story.acceptanceCriteria.map((criterion, index) => (
                            <li key={index} className="flex items-start gap-2 group">
                              <span className="text-muted-foreground mt-1">•</span>
                              {editingCriteriaIndex === index ? (
                                <input
                                  ref={criteriaInputRef}
                                  type="text"
                                  value={editCriteriaValue}
                                  onChange={(e) => setEditCriteriaValue(e.target.value)}
                                  onKeyDown={(e) => {
                                    if (e.key === 'Enter') {
                                      e.preventDefault();
                                      handleSaveCriteria();
                                    } else if (e.key === 'Escape') {
                                      e.preventDefault();
                                      handleCancelEditCriteria();
                                    }
                                  }}
                                  onBlur={handleSaveCriteria}
                                  className="flex-1 bg-transparent border border-border rounded px-2 py-1 outline-none focus:border-ring focus:ring-1  focus:ring-ring transition-all duration-150 text-sm"
                                />
                              ) : (
                                <>
                                  <span
                                    onClick={() => handleStartEditCriteria(index, criterion)}
                                    className="flex-1 cursor-text rounded px-2 py-1 hover:bg-accent transition-colors duration-150 text-sm"
                                  >
                                    {criterion}
                                  </span>
                                  <button
                                    onClick={() => handleRemoveCriteria(index)}
                                    className="opacity-0 group-hover:opacity-100 transition-opacity duration-150 text-muted-foreground hover:text-destructive mt-1"
                                    aria-label="Remove criterion"
                                  >
                                    <X className="w-4 h-4" />
                                  </button>
                                </>
                              )}
                            </li>
                          ))}
                          {isAddingCriteria && (
                            <li className="flex items-start gap-2">
                              <span className="text-muted-foreground mt-1">•</span>
                              <input
                                ref={criteriaInputRef}
                                type="text"
                                value={newCriteriaValue}
                                onChange={(e) => setNewCriteriaValue(e.target.value)}
                                onKeyDown={(e) => {
                                  if (e.key === 'Enter') {
                                    e.preventDefault();
                                    handleAddCriteria();
                                  } else if (e.key === 'Escape') {
                                    e.preventDefault();
                                    setNewCriteriaValue('');
                                    if (!newCriteriaValue.trim()) {
                                      setIsAddingCriteria(false);
                                    }
                                  }
                                }}
                                onBlur={() => {
                                  if (newCriteriaValue.trim()) {
                                    handleAddCriteria();
                                  } else {
                                    setIsAddingCriteria(false);
                                  }
                                }}
                                className="flex-1 bg-transparent border border-border rounded px-2 py-1 outline-none focus:ring-2 focus:ring-ring transition-all duration-150 text-sm"
                                placeholder="New criterion..."
                              />
                            </li>
                          )}
                        </ul>
                        {!isAddingCriteria && (
                          <button
                            onClick={() => setIsAddingCriteria(true)}
                            className={cn(
                              'flex items-center gap-2 mt-3 px-2 py-1 rounded text-sm text-muted-foreground',
                              'hover:bg-accent hover:text-foreground',
                              'transition-colors duration-150'
                            )}
                          >
                            <Plus className="w-4 h-4" />
                            Add criterion
                          </button>
                        )}
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            </div>

            {/* Delete Button */}
            <motion.button
              onClick={() => setShowDeleteConfirm(true)}
              initial={{ opacity: 0 }}
              animate={{ opacity: isHovered ? 1 : 0 }}
              transition={{ duration: 0.12 }}
              className="mt-0.5 text-muted-foreground hover:text-destructive transition-smooth"
              whileHover={{ scale: 1.1 }}
              whileTap={{ scale: 0.95 }}
            >
              <Trash2 className="h-4 w-4" />
            </motion.button>
          </div>
        </div>
      </Card>
    </motion.div>

    <ConfirmDialog
      open={showDeleteConfirm}
      onOpenChange={setShowDeleteConfirm}
      title="Delete Story"
      description={`Are you sure you want to delete "${story.title}"? This action cannot be undone.`}
      confirmLabel="Delete"
      onConfirm={handleDelete}
      variant="danger"
    />

    <StoryRefinePanel
      story={story}
      epicIndex={epicIndex}
      storyIndex={storyIndex}
      open={showRefinePanel}
      onOpenChange={setShowRefinePanel}
      onSave={onUpdate}
    />
    </>
  );
}
