'use client';

import { Story, StoryPoints } from '@/lib/types';
import { Card } from '@/components/ui/card';
import { GripVertical, Trash2, ChevronRight } from 'lucide-react';
import { EditableTitle } from './EditableTitle';
import { EditableSelect } from './EditableSelect';
import { EditableTextarea } from './EditableTextarea';
import { EditableCriteria } from './EditableCriteria';
import { ConfirmDialog } from '@/components/shared/ConfirmDialog';
import { useState } from 'react';
import { useSortable } from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
import { motion, AnimatePresence } from 'framer-motion';

interface StoryCardProps {
  story: Story;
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

export function StoryCard({ story, onUpdate, onDelete }: StoryCardProps) {
  const [isHovered, setIsHovered] = useState(false);
  const [showDescription, setShowDescription] = useState(false);
  const [showCriteria, setShowCriteria] = useState(false);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);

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
                        <EditableTextarea
                          value={story.description}
                          onChange={(description) => onUpdate({ ...story, description })}
                          placeholder="Add story description..."
                        />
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
                        <EditableCriteria
                          value={story.acceptanceCriteria}
                          onChange={(acceptanceCriteria) => onUpdate({ ...story, acceptanceCriteria })}
                        />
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
    </>
  );
}
